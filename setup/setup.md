# Resources Setup

## Resources

1. **Resource Group**
   1. In your azure portal go to resource group and create a new resource group, it is a container that holds all related resources for a project.
      ![](/setup/setup_img/resource_group.png)
   1. Will help manage and organize services like Databricks, Functions, Event Hub, Key Vault, Fabric components, etc. under one logical unit.
   1. You can deploy, monitor, manage, and delete everything in the group together.
   1. After creating a resource group we can now create resources inside this container.
2. **Azure Databricks**
   1. Inside the resource group you had created click on create and search for azure databricks.
      ![](/setup/setup_img/dbw.png)
   1. Name your databricks workspace and choose the pricing tier (if your on azure free trial account you can choose 14 days or premium tier).
   1. Click on Review+create and create your resource.
3. **Azure Functions App**

   1. Choose the consumption plan while creating the function app(cost effective), you pay only for execution time and number of executions, not for idle time.
      ![](/setup/setup_img/fn-app-1.png)

      ![](/setup/setup_img/fp-app-2.png)

   1. Fill out the details required.

   _Use command while creating app if storage option is not showing_

   make sure to create a storage account in the same region you are creating your app.

   az functionapp create --resource-group resourcegroupname --consumption-plan-location eastus --runtime python --runtime-version 3.11 --functions-version 4 --name weather-streaming-app-fp --storage-account weatherstreamingdeva98d --os-type Linux

4. **Event Hub**
   ![](/setup/setup_img/event-hub.png)
   A namespace is basically a container (scope) for one or more Event Hubs.
5. **Azure Key Vault**
   ![](/setup/setup_img/key-vault.png)
   ![](/setup/setup_img/key-vault-2.png)
   1. While creating secret key, make sure to give enough role required to(Key Vault Secrets Officer
      ) user to create key.
6. Fabric Capacity
   1. In your RG go to create and search for fabric
      ![](/setup/setup_img/fabric-sertup-1.png)
   1. Select capacity as minimum as possible for the project to save cost.
   1. Fabric capacity administrator will be same as new user created in [here](#microsoft-fabric-with-azure-personal-account-emailoptional).
   1. After creating fabric capacity go to [fabric](https://app.fabric.microsoft.com/), click on workspace -> and in workspace setting choose fabric capacity as licence and attach the capacity you had created.

## Microsoft Fabric with azure personal account email(optional).

1. create a new user

   1. In your azure account go to microsoft entra id -> user and create a new user (e.g., fabricuser@myorg.onmicrosoft.com).
   2. Assign at least Global Administrator/Fabric Admin role.
   3. You will use this account to create a new fabric account at https://app.fabric.microsoft.com/

2. Add the new Entra user as an Owner

   1. Make sure you’re in the Default Directory and the account that currently owns the subscription (in your personal account email). Navigate to Subscriptions → choose your subscription.
   2. In the subscription blade, go to Access control (IAM).
   3. Click + Add → Add role assignment.
   4. Choose Role = Owner (this gives full rights, including billing).
   5. Under Members, click + Select members.
   6. Search for your new user (e.g., fabricuser@myorg.onmicrosoft.com).
   7. Select it → click Review + assign.

Now login from this newly created account and create a resoure group and inside this group you will be able to create fabric capacity for your fabric account.
