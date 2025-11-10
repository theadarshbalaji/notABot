#!/usr/bin/env python3
import os

import aws_cdk as cdk

from cdk.cdk_stack import CdkStack

# --- START: DEFINE YOUR ENVIRONMENT ---
#
# This is the fix. Replace these placeholders with your
# 12-digit Account ID and your region (e.g., "us-east-1")
#
env_dev = cdk.Environment(
    account="245389823308", 
    region="us-east-1"
)
# --- END: DEFINE YOUR ENVIRONMENT ---


app = cdk.App()
CdkStack(app, "CdkStack",
    # Pass the environment to your stack
    env=env_dev
    
    # We are using the explicit 'env' variable now,
    # so we don't need the old commented-out lines.
)

app.synth()