from simple_salesforce import Salesforce
import subprocess
import json


def connect_to_sf_environment(username: str, domain: str) -> Salesforce:
    sfdx_cmd = subprocess.Popen(f'sf force:org:display --target-org {username} --json', shell=True,
                                stdout=subprocess.PIPE)
    sfdx_info = json.loads(sfdx_cmd.communicate()[0])

    access_token = sfdx_info['result']['accessToken']
    instance_url = sfdx_info['result']['instanceUrl']

    return Salesforce(instance_url=instance_url, session_id=access_token, domain=domain)


if __name__ == '__main__':
    username = 'dfa-release'
    domain = 'test'
    sf = connect_to_sf_environment(username, domain)
    result = sf.restful('tooling/executeAnonymous',
                        {'anonymousBody': 'insert new Account(Name=\'Test\');'})
    print(result)
