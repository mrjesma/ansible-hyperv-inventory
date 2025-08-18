# Ansible Hyper-V Inventory

A custom dynamic inventory script for Ansible AWX/Tower to manage Hyper-V virtual machines.

## Overview

This repository provides a Python script (`hyperv.py`) that integrates with Ansible AWX/Tower to dynamically generate an inventory of Hyper-V virtual machines. The script allows filtering hosts and grouping them based on user-defined Python expressions.

## Features

- **Dynamic Inventory**: Automatically fetches Hyper-V VM details for Ansible AWX/Tower.
- **Custom Filters**: Use Python syntax to filter VMs based on attributes like state or name.
- **Flexible Grouping**: Define groups using Python expressions for dynamic VM categorization.
- **SCM Integration**: Works with source control management (SCM) systems for seamless deployment.

## Prerequisites

- Ansible AWX/Tower
- Hyper-V server with appropriate credentials and **working winrm**

## Installation

### Step 1: Prepare Your SCM Repository

1. **Add the Script**:
   - Copy `hyperv.py` to your SCM repository, or fork this repository.
   - Ensure the script has execution permissions:
     ```bash
     chmod +x hyperv.py
     ```

2. **Configure SCM in AWX**:
   - If not already set up, configure your SCM in AWX/Tower under **Resources > Projects**.

### Step 2: Create a Custom Credential Type

1. Navigate to **Administration > Credential Types** in AWX.
2. Click **Add** to create a new credential type.
3. Configure as follows:

   **Name**: `Hyper-V Credential` (or as desired)

   **Input Configuration**:
   ```yaml
   fields:
     - id: hyperv_username
       type: string
       label: Hyper-V Username
     - id: hyperv_password
       type: string
       label: Hyper-V Password
       secret: true
   required:
     - hyperv_username
     - hyperv_password
   ```

   **Injector Configuration**:
   ```yaml
   env:
     HYPERV_USERNAME: '{{ hyperv_username }}'
     HYPERV_PASSWORD: '{{ hyperv_password }}'
   ```

4. Save the credential type.

### Step 3: Create a Credential

1. Go to **Credentials** in AWX.
2. Click **Add** and select the `Hyper-V Credential` type.
3. Enter the Hyper-V username and password.
4. Save the credential.

### Step 4: Configure the Inventory Source

1. Navigate to **Resources > Inventories** in AWX.
2. Create a new inventory or select an existing one.
3. Go to the **Sources** tab and click **Add**.
4. Configure the source:
   - **Name**: Name the source (e.g., `Hyper-V Source`).
   - **Source**: Select **Sourced from a Project**.
   - **Project**: Choose the project containing `hyperv.py`.
   - **Inventory File**: Select `hyperv.py`.
   - **Credential**: Select the Hyper-V credential created earlier.
   - **Source Variables**:
     ```yaml
     ---
     HYPERV_HOST: <your-hyperv-host>  # e.g., host01

     filters:
       - State == "Running"
       - Name.startswith("dev")

     groups:
       project1: Name.split(" ")[0].endswith("proj1")
       project2: Name.split(" ")[0].endswith("proj2")
     ```
5. Save and click **Sync** to populate the inventory.

## Configuration Options

### Filters

- Define multiple filters using Python syntax.
- Filters are combined with logical **AND**.
- The default behaviour is to filter only "Running" VMs.
- Example: Only include VMs that are running and have names starting with "dev":
  ```yaml
  filters:
    - State == "Running"
    - Name.startswith("dev")
  ```

### Groups

- Define groups with Python expressions to categorize VMs.
- The default behavior is to group all VMs in a group named "hyperv_vms".
- Example: Group VMs based on their name suffixes:
  ```yaml
  groups:
    project1: Name.endswith("proj1")
    project2: Name.endswith("proj2")
  ```

### Hostvars

- For now the hostvars are static and defined inside the script.
- It is gathered the 'Name', 'ComputerName', 'VMId' and 'Stat' (in text-mode).
- Gathering all available data from the `Get-VM` command proved to be a bit slow when converting it back to json.

### Python rules evaluation

- The `hyperv.py`script uses python `ast.literal_eval` to evaluate filters and groups rules.
- It is really unsafe, so use it wizely and with caution.

## Troubleshooting

- **Sync Fails**: Verify the Hyper-V host, credentials, script permissions, filter and group syntax.
- **No Hosts Found**: Check filter syntax and ensure VMs match the criteria.
- **Script Errors**: Ensure `hyperv.py` is executable and compatible with your Python version.

### Running manually

- For debugging purpose you can run the script manually after exporting all variables:
```bash
export HYPERV_HOST=host01
export HYPERV_USERNAME=Administrator
export HYPERV_PASSWORD='MySecurePassword'
export filters="['State == \"Running\"','Name.startswith(\"dev\")']"
export groups="{'project1':'Name.endswith(\"proj1\")', 'project2':'Name.endswith(\"proj2\")'}"

./hyperv.py --list
```
## Contributing

Contributions are welcome! Please submit a pull request or open an issue to discuss improvements or bugs.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
