import json
import uuid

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

    def push(self, item: RequestItem):
        self.item.append(item)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name})"

    def toJSON(self):
        return json.dumps(
            self,
            default=lambda o: o.__dict__,
            sort_keys=True,
            indent=4)



if __name__ == '__main__':
    myuuid = uuid.uuid4()

    collection = PostmanCollection(str(myuuid), 'DFA Collection', 'Collection containing endpoints for Integration Procedures')

    # Iterate over IntegrationProcedure
    # Get all the folders, split by '_', first part is type, second is subtype
    # group them, for each group create new type and add items with sample json
    cpq_type = PostmanItems('CPQ', 'Folder containing IP under CPQ type')
    createQuote_subtype = RequestItem('CreateQuote', '{name=''}}', '{{_endpoint}}/services/apexrest/vlocity_cmt/v1/integrationprocedure/DC_AddToBasket')
    cpq_type.push(createQuote_subtype)

    createQuote_subtype2 = RequestItem('CreateQuote2', '{name=''}}', 'https://dfa2--release0.sandbox.my.salesforce.com/services/apexrest/vlocity_cmt/v1/integrationprocedure/DC_AddToBasket')
    cpq_type.push(createQuote_subtype2)

    collection.push(cpq_type)

    # print(json.dumps(collection))
    print(collection.toJSON())