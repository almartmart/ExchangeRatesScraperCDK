import aws_cdk as core
import aws_cdk.assertions as assertions

from exchanges_rates_cdk.exchanges_rates_cdk_stack import ExchangesRatesCdkStack

# example tests. To run these tests, uncomment this file along with the example
# resource in exchanges_rates_cdk/exchanges_rates_cdk_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = ExchangesRatesCdkStack(app, "exchanges-rates-cdk")
    template = assertions.Template.from_stack(stack)

#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
