# Salesforce Industries REST API Postman Collection Generator

A Python tool for automatically generating Postman collections for Salesforce Industries (Communications Cloud) REST APIs based on sample data.

## Description

This tool scans through sample data directories containing DataRaptor and Integration Procedure configurations and automatically generates a Postman collection with properly formatted API requests. It helps developers and testers quickly set up API testing environments for Salesforce Industries components.

## Features

- Automatically generates Postman collections from sample data
- Supports both DataRaptor and Integration Procedure API endpoints
- Creates appropriate request methods (GET/POST) based on DataRaptor types
- Organizes requests into logical folders by type
- Includes sample request bodies from sample input files
- Uses Postman environment variables for endpoint and authentication

## Installation

1. Clone this repository:
   ```
   git clone https://github.com/yourusername/rest-api-industries-salesforce.git
   cd rest-api-industries-salesforce
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

Run the script with the default sample data directory:

```
python postmanModel.py
```

This will generate a Postman collection file named `communications-cloud-collection-DD-MM-YYYY.postman_collection.json` in the current directory.

### Custom Sample Data Directory

You can specify a custom directory containing your sample data:

```
python postmanModel.py path/to/your/sampleData
```

### Sample Data Structure

The tool expects a specific directory structure for sample data:

```
sampleData/
├── DataRaptor/
│   └── DR-Name/
│       ├── DR-Name_DataPack.json
│       └── DR-Name_SampleInputJson.json
└── IntegrationProcedure/
    └── TYPE_Name/
        └── TYPE_Name_SampleInput.json
```

Where:
- `DR-Name` is the name of your DataRaptor
- `TYPE` is the type category for your Integration Procedure (e.g., CPQ, TMF, etc.)
- `Name` is the name of your Integration Procedure

### Postman Setup

1. Import the generated collection into Postman
2. Create an environment with the following variables:
   - `_endpoint`: Your Salesforce org URL (e.g., https://yourdomain.my.salesforce.com)
   - `_accessToken`: Your Salesforce access token

## Project Structure

- `postmanModel.py`: Main script that generates the Postman collection
- `requirements.txt`: Python dependencies
- `communications-cloud/`: Directory containing sample data for API requests
  - `DataRaptor/`: Sample data for DataRaptor endpoints
  - `IntegrationProcedure/`: Sample data for Integration Procedure endpoints

## Dependencies

- Python 3.6+
- requests ~= 2.31.0
- simple_salesforce

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.