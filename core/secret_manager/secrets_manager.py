import boto3
from botocore.exceptions import ClientError, ProfileNotFound
from aws_secretsmanager_caching import SecretCache, SecretCacheConfig
from core.config import config
import os


def get_secret(secret_name):
    region_name = "ap-southeast-1"

    # Create a Secrets Manager client
    try:
        session = boto3.session.Session(profile_name="default")
        client = session.client(service_name="secretsmanager", region_name=region_name)

        cache_config = SecretCacheConfig()
        cache = SecretCache(config=cache_config, client=client)

        get_secret_value_response = cache.get_secret_string(secret_name)

        return get_secret_value_response
    except Exception as err:
        # this one to handle pipeline cannot read aws config
        if type(err) == ProfileNotFound:
            print("profile not found error aws")
            # this one tho handle secret name in bitbucket var cannot contain characters /
            if "DbCreds" in secret_name:
                return os.environ["DbCreds"]
            return os.environ[secret_name]

    # In this sample we only handle the specific exceptions for the 'GetSecretValue' API.
    # See https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html
    # We rethrow the exception by default.

    # try:
    #     get_secret_value_response = cache.get_secret_string(secret_name)

    #     # get_secret_value_response = client.get_secret_value(
    #     #     SecretId=secret_name
    #     # )
    #     # print("get_secret_value_response: {}".format(get_secret_value_response))
    # except ClientError as e:
    #     # print("response: {}".format(e.response['Error']))
    #     if e.response["Error"]["Code"] == "DecryptionFailureException":
    #         # Secrets Manager can't decrypt the protected secret text using the provided KMS key.
    #         # Deal with the exception here, and/or rethrow at your discretion.
    #         # print(e.response)
    #         raise e
    #     elif e.response["Error"]["Code"] == "InternalServiceErrorException":
    #         # An error occurred on the server side.
    #         # Deal with the exception here, and/or rethrow at your discretion.
    #         # print(e.response)
    #         raise e
    #     elif e.response["Error"]["Code"] == "InvalidParameterException":
    #         # You provided an invalid value for a parameter.
    #         # Deal with the exception here, and/or rethrow at your discretion.
    #         # print(e.response)
    #         raise e
    #     elif e.response["Error"]["Code"] == "InvalidRequestException":
    #         # You provided a parameter value that is not valid for the current state of the resource.
    #         # Deal with the exception here, and/or rethrow at your discretion.
    #         # print(e.response)
    #         raise e
    #     elif e.response["Error"]["Code"] == "ResourceNotFoundException":
    #         # We can't find the resource that you asked for.
    #         # Deal with the exception here, and/or rethrow at your discretion.
    #         # print(e.response)
    #         raise e
    # else:
    #     # Decrypts secret using the associated KMS key.
    #     # Depending on whether the secret is a string or binary, one of these fields will be populated.
    #     # print("get_secret_value_response: {}".format(get_secret_value_response))
    #     return get_secret_value_response
