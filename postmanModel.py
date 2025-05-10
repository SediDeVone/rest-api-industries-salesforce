"""
Postman Collection Generator for Salesforce API Endpoints.

This module provides classes and functions to generate Postman collections
for testing Salesforce API endpoints, particularly for DataRaptor and
Integration Procedures.
"""
import glob
import json
import logging
import os
import sys
import uuid
from collections import defaultdict
from datetime import datetime
from typing import List, Any, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class RequestURL:
    """
    Represents a URL for a Postman request.

    This class parses a URL string into its components (protocol, host, path)
    and provides a string representation.
    """

    def __init__(self, url_path: str) -> None:
        """
        Initialize a RequestURL object.

        Args:
            url_path: The URL string to parse
        """
        self.raw = url_path
        if "://" in url_path:
            # This should work with a proper full endpoint
            self.protocol = url_path.split("://", 1)[0]
            url_without_host = url_path.split("://", 1)[1]
            self.host = url_without_host.split("/")[0].split(".")
            self.path = url_without_host.split("/", 1)[1].split("/")
        else:
            # This should work with {{_endpoint}} variable within Postman
            self.host = url_path.split("/")[0]
            self.path = url_path.split("/", 1)[1].split("/")

    def __repr__(self) -> str:
        """Return a string representation of the RequestURL object."""
        return f"{type(self).__name__}(raw={self.raw})"


class RequestBody:
    """
    Represents the body of a Postman request.

    This class stores the request body content and related options.
    """

    def __init__(self, body: str) -> None:
        """
        Initialize a RequestBody object.

        Args:
            body: The content of the request body
        """
        self.mode = 'raw'
        self.body = body
        self.raw = body
        self.options = '"raw": {"language": "json"}'

    def __repr__(self) -> str:
        """Return a string representation of the RequestBody object."""
        return f"{type(self).__name__}(body={self.body})"


class RequestDetails:
    """
    Represents the details of a Postman request.

    This class combines the request body, URL, headers, and HTTP method.
    """

    def __init__(self, body: str, url_path: str) -> None:
        """
        Initialize a RequestDetails object.

        Args:
            body: The content of the request body
            url_path: The URL string for the request
        """
        self.body = RequestBody(body)
        self.url = RequestURL(url_path)
        self.header: List[HeaderItem] = []
        self.header.append(HeaderItem("Authorization", "Bearer {{_accessToken}}"))
        self.method = "POST"

    def __repr__(self) -> str:
        """Return a string representation of the RequestDetails object."""
        return f"{type(self).__name__}(body={self.body})"

class HeaderItem:
    """
    Represents a header item in a Postman request.

    This class stores a key-value pair for a request header.
    """

    def __init__(self, key: str, value: str) -> None:
        """
        Initialize a HeaderItem object.

        Args:
            key: The header name
            value: The header value
        """
        self.key = key
        self.value = value
        self.type = "text"

    def __repr__(self) -> str:
        """Return a string representation of the HeaderItem object."""
        return f"{type(self).__name__}(key={self.key})"


class RequestItem:
    """
    Represents an item in a Postman collection.

    This class combines a name with request details and response information.
    """

    def __init__(self, name: str, body: str, url_path: str) -> None:
        """
        Initialize a RequestItem object.

        Args:
            name: The name of the request item
            body: The content of the request body
            url_path: The URL string for the request
        """
        self.name = name
        self.request = RequestDetails(body, url_path)
        self.response: List[Any] = []

    def __repr__(self) -> str:
        """Return a string representation of the RequestItem object."""
        return f"{type(self).__name__}(name={self.name})"


class PostmanItems:
    """
    Represents a folder of items in a Postman collection.

    This class groups related request items together with a name and description.
    """

    def __init__(self, name: str, description: str) -> None:
        """
        Initialize a PostmanItems object.

        Args:
            name: The name of the folder
            description: The description of the folder
        """
        self.name = name
        self.item: List[RequestItem] = []
        self.description = description

    def push(self, item: RequestItem) -> None:
        """
        Add a request item to this folder.

        Args:
            item: The RequestItem to add
        """
        self.item.append(item)

    def __repr__(self) -> str:
        """Return a string representation of the PostmanItems object."""
        return f"{type(self).__name__}(name={self.name})"


class PostmanInfo:
    """
    Represents the information section of a Postman collection.

    This class stores metadata about the collection such as ID, name, and description.
    """

    def __init__(self, unique_id: str, name: str, description: str) -> None:
        """
        Initialize a PostmanInfo object.

        Args:
            unique_id: The unique identifier for the collection
            name: The name of the collection
            description: The description of the collection
        """
        self._postman_id = unique_id
        self.name = name
        self.description = description
        self.schema = "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
        self._exporter_id = None

    def __repr__(self) -> str:
        """Return a string representation of the PostmanInfo object."""
        return f"{type(self).__name__}(name={self.name})"


class PostmanCollection:
    """
    Represents a complete Postman collection.

    This class is the top-level container for a Postman collection containing
    information and folders of request items.
    """

    def __init__(self, unique_id: str, name: str, description: str) -> None:
        """
        Initialize a PostmanCollection object.

        Args:
            unique_id: The unique identifier for the collection
            name: The name of the collection
            description: The description of the collection
        """
        self.info = PostmanInfo(unique_id, name, description)
        self.item: List[PostmanItems] = []

    def push(self, item: PostmanItems) -> None:
        """
        Add a folder of items to this collection.

        Args:
            item: The PostmanItems folder to add
        """
        self.item.append(item)

    def __repr__(self) -> str:
        """Return a string representation of the PostmanCollection object."""
        return f"{type(self).__name__}(name={self.info.name})"

    def to_json(self) -> str:
        """
        Convert the collection to a JSON string.

        Returns:
            A JSON string representation of the collection
        """
        return json.dumps(
            self,
            default=lambda o: o.__dict__,
            sort_keys=True,
            indent=4)


def process_dataraptor_folder(dataraptor_path: str) -> Optional[PostmanItems]:
    """
    Process DataRaptor folders to create Postman items.

    Args:
        dataraptor_path: Path to the DataRaptor folder

    Returns:
        A PostmanItems object containing DataRaptor requests, or None if no items were created
    """
    if not os.path.exists(dataraptor_path):
        logger.warning(f"DataRaptor path does not exist: {dataraptor_path}")
        return None

    dataraptor_items = PostmanItems('DataRaptor', 'Folder containing DataRaptor endpoints')

    for dr_dir in os.listdir(dataraptor_path):
        dr_full_path = os.path.join(dataraptor_path, dr_dir)
        if not os.path.isdir(dr_full_path):
            continue

        datapack_files = glob.glob(os.path.join(dr_full_path, '*_DataPack.json'))
        if not datapack_files:
            # If no DataPack.json file is found, create a placeholder
            logger.warning(f"No DataPack.json found in {dr_full_path}, creating placeholder")
            placeholder_item = RequestItem(dr_dir, '{}', '{{_endpoint}}/placeholder')
            dataraptor_items.push(placeholder_item)
            continue

        datapack_file = datapack_files[0]
        try:
            with open(datapack_file, 'r') as f:
                datapack_data = json.loads(f.read())
                dr_type = datapack_data.get('Type', '')
        except Exception as e:
            logger.error(f"Error reading {datapack_file}: {e}")
            dr_type = ''

        # Find the SampleInput.json file
        input_files = glob.glob(os.path.join(dr_full_path, '*_SampleInputJson.json'))
        if not input_files:
            input_files = glob.glob(os.path.join(dr_full_path, '*_InputJson.json'))

        if input_files:
            file = input_files[0]
            try:
                with open(file, 'r') as f:
                    input_content = f.read()
                    data = json.loads(input_content)
            except Exception as e:
                logger.error(f"Error reading {file}: {e}")
                input_content = '{}'
                data = {}
        else:
            logger.warning(f"No input file found in {dr_full_path}")
            input_content = '{}'
            data = {}

        # Create the appropriate request item based on the DataRaptor type
        request_item = None
        if dr_type.lower() != 'load':
            # For non-Load type, use the GET method with query parameters
            try:
                query_params = []
                for key, value in data.items():
                    if value is not None:
                        # Convert value to string if it's not already
                        if isinstance(value, (list, dict)):
                            value = json.dumps(value)
                        query_params.append(f"{key}={value}")

                query_string = '&'.join(query_params)
                if query_string:
                    url = f"{{{{_endpoint}}}}/services/apexrest/vlocity_cmt/v2/DataRaptor/{dr_dir}/?{query_string}"
                else:
                    url = f"{{{{_endpoint}}}}/services/apexrest/vlocity_cmt/v2/DataRaptor/{dr_dir}/"

                request_item = RequestItem(dr_dir, '', url)
                request_item.request.method = "GET"
            except Exception as e:
                logger.error(f"Error creating GET request for {dr_dir}: {e}")
                logger.error(f"Skipping record {data}")
                logger.error(f"Skipping path {dr_full_path}")
        else:
            # For Load type, use POST method with modified payload
            url = f"{{{{_endpoint}}}}/services/apexrest/vlocity_cmt/v2/DataRaptor/{dr_dir}"
            # Create a new payload with bundleName and objectList
            new_payload = {
                "bundleName": dr_dir,
                "objectList": data
            }
            # Convert to JSON string
            new_payload_str = json.dumps(new_payload)
            request_item = RequestItem(dr_dir, new_payload_str, url)
            request_item.request.method = "POST"

        if request_item:
            dataraptor_items.push(request_item)

    # Return the items if any were created, otherwise None
    return dataraptor_items if dataraptor_items.item else None


def process_integration_procedure_folder(ip_path: str) -> List[PostmanItems]:
    """
    Process IntegrationProcedure folders to create Postman items.

    Args:
        ip_path: Path to the IntegrationProcedure folder

    Returns:
        A list of PostmanItems objects containing IntegrationProcedure requests
    """
    result = []

    if not os.path.exists(ip_path):
        logger.warning(f"IntegrationProcedure path does not exist: {ip_path}")
        return result

    ip_types = defaultdict(list)

    for ip_dir in os.listdir(ip_path):
        ip_full_path = os.path.join(ip_path, ip_dir)
        if not os.path.isdir(ip_full_path):
            continue

        parts = ip_dir.split('_')
        if len(parts) <= 1:
            logger.warning(f"Skipping directory with invalid name format: {ip_dir}")
            continue

        ip_type = parts[0]
        input_files = glob.glob(os.path.join(ip_full_path, '*_SampleInput.json'))

        for file in input_files:
            file_name = os.path.basename(file)
            file_parts = file_name.split('_')

            if len(file_parts) <= 1:
                logger.warning(f"Skipping file with invalid name format: {file_name}")
                continue

            # The first part is the type, the second part is the name
            request_type = file_parts[0]
            request_name = file_parts[1]

            try:
                with open(file, 'r') as f:
                    input_content = f.read()
            except Exception as e:
                logger.error(f"Error reading {file}: {e}")
                input_content = '{}'

            url = f"{{{{_endpoint}}}}/services/apexrest/vlocity_cmt/v1/integrationprocedure/{request_type}_{request_name}"
            request_item = RequestItem(request_name, input_content, url)
            ip_types[ip_type].append(request_item)

    # Create PostmanItems for each type
    for ip_type, items in ip_types.items():
        if not items:
            continue

        postman_items = PostmanItems(ip_type, f'Folder containing IP under {ip_type} type')
        for item in items:
            postman_items.push(item)
        result.append(postman_items)

    return result


def process_data(data_path: str) -> PostmanCollection:
    """
    Process the data folder to create a Postman collection.

    Args:
        data_path: Path to the data folder containing DataRaptor and IntegrationProcedure subfolders

    Returns:
        A Postman collection with items for DataRaptor and IntegrationProcedure
    """
    logger.info(f"Processing data from {data_path}")
    collection = PostmanCollection(
        str(uuid.uuid4()), 
        'Communications Cloud Collection', 
        'Collection containing endpoints for Integration Procedures'
    )

    # Process DataRaptor folders
    dataraptor_path = os.path.join(data_path, 'DataRaptor')
    dataraptor_items = process_dataraptor_folder(dataraptor_path)
    if dataraptor_items:
        collection.push(dataraptor_items)
        logger.info(f"Added {len(dataraptor_items.item)} DataRaptor items to collection")

    # Process IntegrationProcedure folders
    ip_path = os.path.join(data_path, 'IntegrationProcedure')
    ip_items_list = process_integration_procedure_folder(ip_path)
    for ip_items in ip_items_list:
        collection.push(ip_items)
        logger.info(f"Added {len(ip_items.item)} IntegrationProcedure items of type {ip_items.name} to collection")

    return collection

if __name__ == '__main__':
    try:
        # Parse command line arguments
        if len(sys.argv) > 1:
            folder_name = sys.argv[1]
        else:
            folder_name = 'communications-cloud'
            logger.info(f"No folder name provided, using default: {folder_name}")

        # Check if the folder exists
        if not os.path.exists(folder_name):
            logger.error(f"Folder {folder_name} does not exist")
            sys.exit(1)

        # Process data and generate collection
        collection = process_data(folder_name)

        # Generate filename with the current date
        current_date = datetime.now().strftime('%d-%m-%Y')
        filename = f'communications-cloud-collection-{current_date}.postman_collection.json'

        # Write a collection to file
        with open(filename, 'w') as f:
            f.write(collection.to_json())

        logger.info(f"Collection saved to {filename}")
    except Exception as e:
        logger.error(f"An error occurred: {e}", exc_info=True)
        sys.exit(1)
