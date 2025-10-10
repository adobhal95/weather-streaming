## Data Ingestion steps

### Databricks

1. Create and setup Event Hub
   1. Open event hub namespace inside your RG and click on create event hub.
   1. Name your event hub namespace and set partition count to 1.
   1. Give required access to azure databrics to event hub(can use Shared access or RBAC).
   1. **SAS:** Inside your event hub go to setting -> shared access policy and click on add to add new policy and tick on _send_ and name your policy. A _Primary connection string_ will be created and will be using this string url to connect with databricks. Store this value in key vault secrets.
1. Create Cluster in databricks
   1. Launch databricks workspace and create a personal compute give your cluster name and uncheck the ML option as it's not required.
   1. For termination of cluster you can uncheck this as we are creating a streaming based project but make sure to terminate the cluster after the project.
1. Install event hub libraries in cluster
   1. Will be creating notebook in databrick and writing code to send data to event hub. For sending events to event hub we need a python library(azure-eventhub) to send data.
   1. Compute -> your cluster -> libraries -> install new -> chose pypi -> package name: _azure-eventhub==azure-eventhub==5.15.0_
   1. Restart the cluster.
1. Send Test event from databricks to event hub.
   [Documentation](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-python-get-started-send?tabs=connection-string%2Croles-azure-portal#send-events)
1. Config key vault secrets to databricks

   1. Establish connection between databricks workspace and key vault.
      [Documentation](https://docs.databricks.com/aws/en/security/secrets/?language=Databricks%C2%A0workspace%C2%A0UI)
   1. Replace https://<databricks-instance>#secrets/createScope databricks-instance with your workspace url it will and enter the link in browser.
      ![screate scope](/setup/setup_img/create-scope.png)
      Can name anything you want, for DNS and resouce id go to key vault resource -> settings -> properties

      DNS Name = Vault URI
      Resource ID is same

      Fill this value here.

   1. Now to access secrets inside databricks you need to assign specific role from key vault to databricks, you can use service principle or managed identity to access secrets.
      Go to key-vault->IAM->add role->_Key Vault Secrets User_->User, group, or service principal-> then search for azuredatabricks and select it.
      azuredatabricks is universal id(service principal) for tenant level.

1. Test Weather API in databricks notebook
1. Develop complete code for getting weather data.

   Will be using forecast,current weather,alerts to build a real time alert for this project

1. Weather Api ingestion from databricks to event hub continuosly every 30 seconds.

### Azure functions app

1.  We have several ways to create functions, here i am choosing vs code desktop to create function.
1.  In vs code search for azure functions in extension and install it.
1.  click on azure in extension
1.  sign in to azure from vs code
    ![](/setup/setup_img/azure-function-app.png)
    [documentation](https://learn.microsoft.com/en-us/azure/azure-functions/functions-develop-vs-code?tabs=node-v4%2Cpython-v2%2Cisolated-process%2Cquick-create&pivots=programming-language-csharp)

        Make sure to select trigger type: time
        cron job: */30 * * * * *

1.  Enable Managed Identity for your Function App. Go to function app -> settings -> identity, toggle on the status. A unique id(managed identity) will be generated to this function app, that can be used to provide any required access to this function app.
1.  Inside the event hub -> iam -> assign the role _Azure Event Hubs Data Sender_ to azure function app
1.  Give Access to Key Vault

    1. Go to your Key Vault → Access policies.
    1. Click + add role assignment.

       **Choose:**

       1. Role: Key Vault Secrets User
       1. Principal: your Function App’s Managed Identity (from Step 5)
       1. Save the policy.

1.  Deploy local app to azure function app. 1. Right-click on your local Function App folder in VS Code or click on azure extension and in workspace their is local project, click on upload icon and select the function app.

**Now both of these options will send data to event hub every 30 seconds.**
