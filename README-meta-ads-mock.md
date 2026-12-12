# Meta Ads Insights Python Mock

A local, dependency-free mock for the Meta Marketing API Ad Account Insights route. It returns the editable response in meta_ads_response.json.

## Run it

Requires Python 3.10 or newer. Keep this file and meta_ads_response.json in the same folder.

~~~powershell
cd "<folder containing these files>"
python .\meta_ads_mock.py
~~~

The mock listens on http://127.0.0.1:8001.

## Send a request from Postman

- Method: GET
- URL: http://127.0.0.1:8001/v27.0/act_123456789/insights
- Authorization: Bearer Token
- Token: dev-meta-token

You can add Meta-style query parameters such as fields or date_preset. The mock ignores those parameters and returns the saved response, so edit meta_ads_response.json to customize the response. The file is reloaded on every request.

For Postman Web, use the Desktop Agent to reach localhost. The Postman desktop app can access localhost directly.

## Configure a local test token

Set this environment variable before starting the server:

~~~powershell
$env:META_ADS_ACCESS_TOKEN = "your-local-test-token"
python .\meta_ads_mock.py
~~~

Then use that same value as the Postman Bearer Token. The mock checks only that it matches this local value; it does not contact Meta or validate a real Meta token. Do not use a production access token for mock calls.

## Routes

- GET /v27.0/act_123456789/insights
- GET /act_123456789/insights
- GET /health

The account insights path follows Meta's Graph API route shape. The latest Graph API version is configured as v27.0; you can override the response header and printed example path with META_GRAPH_API_VERSION.