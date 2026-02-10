#!/usr/bin/env python3
"""
SAM Deployment Script
Reads environment variables from .env file and deploys the SAM template
"""

import os
import sys
import subprocess
import logging
from pathlib import Path
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_environment_variables(env_file='.env'):
    """
    Load environment variables from .env file
    
    Args:
        env_file (str): Path to the .env file
    
    Returns:
        bool: True if successful, False otherwise
    """
    env_path = Path(env_file)
    
    if not env_path.exists():
        logger.error(f"Error: {env_file} file not found.")
        logger.info("Please create a .env file with the required variables.")
        return False
    
    logger.info(f"Loading environment variables from {env_file}")
    load_dotenv(env_path)
    return True


def validate_environment_variables():
    """
    Validate required environment variables
    
    Returns:
        bool: True if all required variables are set, False otherwise
    """
    required_vars = [
        'AWS_REGION',
        'AWS_PROFILE',
        'STACK_NAME'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        logger.error(f"Missing required environment variables: {', '.join(missing_vars)}")
        return False
    
    logger.info("All required environment variables are set.")
    return True


def run_command(command, description):
    """
    Execute a shell command and handle errors
    
    Args:
        command (list): Command to execute as a list
        description (str): Description of the command for logging
    
    Returns:
        bool: True if successful, False otherwise
    """
    logger.info(f"Running: {description}")
    logger.info(f"Command: {' '.join(command)}")
    logger.debug(f"Command: {' '.join(command)}")
    
    try:
        result = subprocess.run(
            command,
            check=True,
            capture_output=False
        )
        logger.info(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"✗ {description} failed with exit code {e.returncode}")
        return False
    except FileNotFoundError:
        logger.error("Error: SAM CLI not found. Please install AWS SAM CLI.")
        return False


def build_sam_template():
    """
    Build the SAM template
    
    Returns:
        bool: True if successful, False otherwise
    """
    command = ['sam', 'build']
    return run_command(command, "SAM Build")


def deploy_sam_template():
    """
    Deploy the SAM template with guided mode
    
    Returns:
        bool: True if successful, False otherwise
    """
    aws_region = os.getenv('AWS_REGION')
    aws_profile = os.getenv('AWS_PROFILE')
    stack_name = os.getenv('STACK_NAME')
    s3_bucket = os.getenv('SAM_S3_BUCKET', '')
    bucket_name = os.getenv('BUCKET_NAME', '')
    lambda_function_name = os.getenv('LAMBDA_FUNCTION_NAME', '')
    endpoint_url = os.getenv('ENDPOINT_URL', '')
    
    command = ['sam', 'deploy']
    
    if aws_region:
        command.extend(['--region', aws_region])
    
    if aws_profile:
        command.extend(['--profile', aws_profile])
    
    if stack_name:
        command.extend(['--stack-name', stack_name])
    
    if s3_bucket:
        command.extend(['--s3-bucket', s3_bucket])
    
    # Add guided mode for first deployment or use --no-confirm-changeset for CI/CD
    if os.getenv('GUIDED_MODE', 'true').lower() == 'true':
        command.append('--guided')
    else:
        command.append('--no-confirm-changeset')
    
    # Build parameter overrides from environment variables
    parameter_overrides_list = []
    if bucket_name:
        parameter_overrides_list.append(f"BucketName={bucket_name}")
    if lambda_function_name:
        parameter_overrides_list.append(f"LambdaFunctionName={lambda_function_name}")
    if endpoint_url:
        parameter_overrides_list.append(f"ApiUrl={endpoint_url}")
    
    # Add any additional parameter overrides from the PARAMETER_OVERRIDES variable
    custom_overrides = os.getenv('PARAMETER_OVERRIDES', '').strip()
    if custom_overrides:
        parameter_overrides_list.append(custom_overrides)
    
    if parameter_overrides_list:
        parameter_overrides = ' '.join(parameter_overrides_list)
        command.extend(['--parameter-overrides', parameter_overrides])
    
    return run_command(command, "SAM Deploy")


def main():
    """
    Main deployment function
    """
    logger.info("=" * 60)
    logger.info("AWS SAM Deployment Script")
    logger.info("=" * 60)
    
    # Load environment variables
    if not load_environment_variables():
        sys.exit(1)
    
    # Validate environment variables
    if not validate_environment_variables():
        sys.exit(1)
    
    logger.info(f"AWS Region: {os.getenv('AWS_REGION')}")
    logger.info(f"AWS Profile: {os.getenv('AWS_PROFILE')}")
    logger.info(f"Stack Name: {os.getenv('STACK_NAME')}")
    logger.info(f"S3 Bucket Name: {os.getenv('BUCKET_NAME')}")
    logger.info(f"Lambda Function Name: {os.getenv('LAMBDA_FUNCTION_NAME')}")
    logger.info("-" * 60)
    
    # Build SAM template
    if not build_sam_template():
        logger.error("Build failed. Exiting.")
        sys.exit(1)
    
    # Deploy SAM template
    if not deploy_sam_template():
        logger.error("Deployment failed. Exiting.")
        sys.exit(1)
    
    logger.info("=" * 60)
    logger.info("✓ Deployment completed successfully!")
    logger.info("=" * 60)


if __name__ == '__main__':
    main()
