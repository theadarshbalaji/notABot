from aws_cdk import (
    Stack,
    Duration,
    RemovalPolicy,  # Import is correct
    aws_dynamodb as dynamodb,
    aws_lambda as lambda_,
    aws_apigateway as apigw, # This is our 'apigw' alias
)
from constructs import Construct

class CdkStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # 1. DynamoDB Table for Reports
        reports_table = dynamodb.Table(
            self, "ReportsTable",
            partition_key=dynamodb.Attribute(
                name="analysis_id",
                type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.DESTROY 
        )

        # 2. The Orchestrator Lambda Function
        orchestrator_lambda = lambda_.Function(
            self, "OrchestratorLambda",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="app.handler",
            code=lambda_.Code.from_asset("../lambda/orchestrator"),
            timeout=Duration.seconds(30),
            environment={
                "REPORTS_TABLE_NAME": reports_table.table_name
            }
        )

        # 3. Grant the Lambda permission to write to the DynamoDB table
        reports_table.grant_read_write_data(orchestrator_lambda)

        # 4. API Gateway REST API
        api = apigw.RestApi(
            self, "CodebaseGuruAPI",
            rest_api_name="CodebaseGuru API",
            description="API for repository analysis.",
            default_cors_preflight_options=apigw.CorsOptions(
                allow_origins=apigw.Cors.ALL_ORIGINS,
                allow_methods=apigw.Cors.ALL_METHODS, # <-- THIS WAS THE TYPO, NOW FIXED
                allow_headers=apigw.Cors.DEFAULT_HEADERS
            )
        )

        # 5. Create the '/analyze' resource
        analyze_resource = api.root.add_resource("analyze")

        # 6. Add the POST method to '/analyze'
        analyze_integration = apigw.LambdaIntegration(orchestrator_lambda)
        analyze_resource.add_method("POST", analyze_integration)