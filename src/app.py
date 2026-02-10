import json
import requests
import logging
from urllib.parse import urljoin

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Environment variables for remote server configuration
REMOTE_SERVER_URL = "https://your-remote-server.com/api/upload"  # Update with your server URL


def lambda_handler(event, context):
    """
    Lambda handler that is triggered when a PDF file is uploaded to S3.
    Extracts the S3 path and sends it to a remote server.
    
    Args:
        event: S3 event containing bucket and key information
        context: Lambda context object
    
    Returns:
        dict: Response object with status code and message
    """
    try:
        # Extract S3 bucket and key from the event
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = event['Records'][0]['s3']['object']['key']
        
        # Construct the S3 URI
        s3_path = f"s3://{bucket}/{key}"
        
        logger.info(f"Processing file: {s3_path}")
        
        # Prepare the payload to send to the remote server
        payload = {
            "s3_path": s3_path,
            "bucket": bucket,
            "key": key
        }
        
        # Send the S3 path to the remote server
        response = requests.post(
            REMOTE_SERVER_URL,
            json=payload,
            timeout=30
        )
        
        # Check if the request was successful
        if response.status_code == 200:
            logger.info(f"Successfully uploaded S3 path to remote server: {s3_path}")
            return {
                "statusCode": 200,
                "body": json.dumps({
                    "message": "S3 path sent to remote server",
                    "s3_path": s3_path
                })
            }
        else:
            logger.error(f"Remote server returned status {response.status_code}: {response.text}")
            return {
                "statusCode": response.status_code,
                "body": json.dumps({
                    "message": "Failed to send S3 path to remote server",
                    "error": response.text
                })
            }
    
    except KeyError as e:
        logger.error(f"Missing key in S3 event: {str(e)}")
        return {
            "statusCode": 400,
            "body": json.dumps({
                "message": "Invalid S3 event format",
                "error": str(e)
            })
        }
    
    except requests.exceptions.RequestException as e:
        logger.error(f"Error communicating with remote server: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({
                "message": "Error sending S3 path to remote server",
                "error": str(e)
            })
        }
    
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({
                "message": "An unexpected error occurred",
                "error": str(e)
            })
        }
