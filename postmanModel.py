import json
import uuid
import os
import glob
import sys
from datetime import datetime
from collections import defaultdict

class RequestURL:
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls)

    def __init__(self, url_path):
        self.raw = url_path
        if "://" in url_path:
            # this should work with proper full endpoint
            self.protocol = url_path.split("://", 1)[0]
            url_without_host = url_path.split("://", 1)[1]
            self.host = url_without_host.split("/")[0].split(".")
            self.path = url_without_host.split("/", 1)[1].split("/")
        else:
            # this should work with {{_endpoint}} variable within Postman
            self.host = url_path.split("/")[0]
            self.path = url_path.split("/", 1)[1].split("/")

    def __repr__(self) -> str:
        return f"{type(self).__name__}(raw={self.raw})"


class RequestBody:
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls)

    def __init__(self, body):
        self.mode = 'raw'
        self.body = body
        self.raw = body
        self.options = '"raw": {"language": "json"}'

    def __repr__(self) -> str:
        return f"{type(self).__name__}(body={self.body})"


class RequestDetails:
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls)

    def __init__(self, body, url_path):
        self.body = RequestBody(body)
        self.url = RequestURL(url_path)
        self.header = list()
        self.header.append(HeaderItem("Authorization", "Bearer {{_accessToken}}"))
        self.method = "POST"

    def __repr__(self) -> str:
        return f"{type(self).__name__}(body={self.body})"

class HeaderItem:
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls)

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.type = "text"

    def __repr__(self) -> str:
        return f"{type(self).__name__}(key={self.key})"


class RequestItem:
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls)

    def __init__(self, name, body, url_path):
        self.name = name
        self.request = RequestDetails(body, url_path)
        self.response = list()

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name})"


class PostmanItems:
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls)

    def __init__(self, name, description):
        self.name = name
        self.item = list()
        self.description = description

    def push(self, item: RequestItem):
        self.item.append(item)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name})"


class PostmanInfo:
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls)

    def __init__(self, unique_id, name, description):
        self._postman_id = unique_id
        self.name = name
        self.description = description
        self.schema = "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
        self._exporter_id = None

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name})"


class PostmanCollection:
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls)

    def __init__(self, unique_id, name, description):
        self.info = PostmanInfo(unique_id, name, description)
        self.item = list()

    def push(self, item: PostmanItems):
        self.item.append(item)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name})"

    def to_json(self):
        return json.dumps(
            self,
            default=lambda o: o.__dict__,
            sort_keys=True,
            indent=4)


def process_sample_data(sample_data_path):
    """
    Process the sampleData folder to create a Postman collection.

    Args:
        sample_data_path (str): Path to the sampleData folder

    Returns:
        PostmanCollection: A Postman collection with items for DataRaptor and IntegrationProcedure
    """
    collection = PostmanCollection(str(uuid.uuid4()), 'Communications Cloud Collection', 'Collection containing endpoints for Integration Procedures')

    # Process DataRaptor folders
    dataraptor_path = os.path.join(sample_data_path, 'DataRaptors')
    if os.path.exists(dataraptor_path):
        dataraptor_items = PostmanItems('DataRaptor', 'Folder containing DataRaptor endpoints')

        # Get all directories in the DataRaptor folder
        for dr_dir in os.listdir(dataraptor_path):
            dr_full_path = os.path.join(dataraptor_path, dr_dir)
            if os.path.isdir(dr_full_path):
                # Find the DataPack.json file to determine the DataRaptor type
                datapack_files = glob.glob(os.path.join(dr_full_path, f'*_DataPack.json'))
                if datapack_files:
                    datapack_file = datapack_files[0]
                    try:
                        with open(datapack_file, 'r') as f:
                            datapack_data = json.loads(f.read())
                            dr_type = datapack_data.get('Type', '')
                    except Exception as e:
                        print(f"Error reading {datapack_file}: {e}")
                        dr_type = ''

                    # Find the SampleInput.json file
                    sample_input_files = glob.glob(os.path.join(dr_full_path, f'*_SampleInputJson.json'))
                    if not sample_input_files:
                        sample_input_files = glob.glob(os.path.join(dr_full_path, f'*_InputJson.json'))

                    if sample_input_files:
                        sample_file = sample_input_files[0]
                        try:
                            with open(sample_file, 'r') as f:
                                sample_input = f.read()
                                sample_data = json.loads(sample_input)
                        except Exception as e:
                            print(f"Error reading {sample_file}: {e}")
                            sample_input = '{}'
                            sample_data = {}
                    else:
                        sample_input = '{}'
                        sample_data = {}

                    # Create the appropriate request item based on the DataRaptor type
                    if dr_type.lower() != 'load':
                        # For Load type, use POST method with empty body and URL with query parameters
                        query_params = []
                        for key, value in sample_data.items():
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
                    else:
                        # For other types, use POST method with modified payload
                        url = f"{{{{_endpoint}}}}/services/apexrest/vlocity_cmt/v2/DataRaptor/{dr_dir}"
                        # Create new payload with bundleName and objectList
                        new_payload = {
                            "bundleName": dr_dir,
                            "objectList": sample_data
                        }
                        # Convert to JSON string
                        new_payload_str = json.dumps(new_payload)
                        request_item = RequestItem(dr_dir, new_payload_str, url)
                        request_item.request.method = "POST"

                    dataraptor_items.push(request_item)
                else:
                    # If no DataPack.json file is found, create a placeholder
                    placeholder_item = RequestItem(dr_dir, '{}', '{{_endpoint}}/placeholder')
                    dataraptor_items.push(placeholder_item)

        # Add DataRaptor items to collection if any were created
        if dataraptor_items.item:
            collection.push(dataraptor_items)

    # Process IntegrationProcedure folders
    ip_path = os.path.join(sample_data_path, 'IntegrationProcedure')
    if os.path.exists(ip_path):
        # Dictionary to group items by type
        ip_types = defaultdict(list)

        # Get all directories in the IntegrationProcedure folder
        for ip_dir in os.listdir(ip_path):
            ip_full_path = os.path.join(ip_path, ip_dir)
            if os.path.isdir(ip_full_path):
                # Split the directory name by '_' and take the first part as the type
                parts = ip_dir.split('_')
                if len(parts) > 1:
                    ip_type = parts[0]

                    # Find all SampleInput.json files
                    sample_input_files = glob.glob(os.path.join(ip_full_path, f'*_SampleInput.json'))

                    for sample_file in sample_input_files:
                        # Get the file name without path and extension
                        file_name = os.path.basename(sample_file)
                        file_parts = file_name.split('_')

                        if len(file_parts) > 1:
                            # First part is the type, second part is the name
                            request_type = file_parts[0]
                            request_name = file_parts[1]

                            # Read the sample input file
                            try:
                                with open(sample_file, 'r') as f:
                                    sample_input = f.read()
                            except Exception as e:
                                print(f"Error reading {sample_file}: {e}")
                                sample_input = '{}'

                            # Create the URL
                            url = f"{{{{_endpoint}}}}/services/apexrest/vlocity_cmt/v1/integrationprocedure/{request_type}_{request_name}"

                            # Create the request item
                            request_item = RequestItem(request_name, sample_input, url)

                            # Add to the appropriate type group
                            ip_types[ip_type].append(request_item)

        # Create PostmanItems for each type and add to collection
        for ip_type, items in ip_types.items():
            postman_items = PostmanItems(ip_type, f'Folder containing IP under {ip_type} type')
            for item in items:
                postman_items.push(item)
            collection.push(postman_items)

    return collection

if __name__ == '__main__':
    # Check if a folder name was provided as a command-line argument
    if len(sys.argv) > 1:
        folder_name = sys.argv[1]
    else:
        folder_name = 'sampleData'  # Default to 'sampleData' if no argument is provided

    # Process the specified folder
    collection = process_sample_data(folder_name)

    # Generate filename with current date in DD-MM-YYYY format
    current_date = datetime.now().strftime('%d-%m-%Y')
    filename = f'communications-cloud-collection-{current_date}.postman_collection.json'

    # Save the collection to the file
    with open(filename, 'w') as f:
        f.write(collection.to_json())

    print(f"Collection saved to {filename}")
