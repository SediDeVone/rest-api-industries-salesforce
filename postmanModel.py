import json
import uuid
import os
import glob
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
        self.method = "POST"

    def __repr__(self) -> str:
        return f"{type(self).__name__}(body={self.body})"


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

    # Process DataRaptor folders (create placeholders)
    dataraptor_path = os.path.join(sample_data_path, 'DataRaptor')
    if os.path.exists(dataraptor_path):
        dataraptor_items = PostmanItems('DataRaptor', 'Folder containing DataRaptor placeholders')

        # Get all directories in the DataRaptor folder
        for dr_dir in os.listdir(dataraptor_path):
            dr_full_path = os.path.join(dataraptor_path, dr_dir)
            if os.path.isdir(dr_full_path):
                # Create a placeholder for each DataRaptor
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
    # Process the sampleData folder
    collection = process_sample_data('sampleData')

    # Output the collection as JSON
    print(collection.to_json())
