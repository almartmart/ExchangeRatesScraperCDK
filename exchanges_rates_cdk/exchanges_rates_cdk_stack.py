from aws_cdk import (
    Stack,
    aws_dynamodb as dynamodb,
    aws_lambda as lambda_,
    RemovalPolicy,
    aws_iam as iam,
    Duration,
    aws_events as events,
    aws_events_targets as targets,
    )
from constructs import Construct

class ExchangesRatesCdkStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        table = dynamodb.Table(
            self,
            "ExchangeRatesTable",
            partition_key=dynamodb.Attribute(
                name="base",
                type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name="timestamp",
                type=dynamodb.AttributeType.STRING
            ),
            removal_policy=RemovalPolicy.DESTROY
        )

        lambda_function = lambda_.Function(
            self,
            "ExchangeRatesScraper",
            runtime=lambda_.Runtime.PYTHON_3_11,
            handler="handler.handler",
            code=lambda_.Code.from_asset("lambda"),
            environment={
                "TABLE_NAME": table.table_name,
                "API_KEY_PARAM": "/exchanges-rates/api-key"
            },
        )

        table.grant_write_data(lambda_function)

        lambda_function.add_to_role_policy(iam.PolicyStatement(
            actions=["ssm:GetParameter"],
            resources=[f"arn:aws:ssm:eu-west-3:{self.account}:parameter/exchanges-rates/api-key"]
        ))

        rule = events.Rule(
            self,
            "ScheduledScraper",
            schedule=events.Schedule.rate(Duration.hours(1)),
            targets=[targets.LambdaFunction(lambda_function)]
        )
