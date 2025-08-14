#!/usr/bin/env python

import json
import argparse
import winrm
import os
import ast


def empty_inventory():
    return {"_meta": {"hostvars": {}}}


def get_hyperv_vms(host, username, password):
    # Initialize WinRM session
    session = winrm.Session(
        target=host,
        auth=(username, password),
        transport='credssp',
        server_cert_validation='ignore'
    )

    # PowerShell command to get Hyper-V VMs
    # ps_script = "Get-VM | ConvertTo-Json -Depth 3 -Compress"
    ps_script = """
        $properties = @(
            "Name",
            "ComputerName",
            "VMId",
            @{ Name = "State"; Expression = { $_.State.ToString() } }
        )
        Get-VM | Select-Object $properties | ConvertTo-Json -Compress
    """

    # Execute PowerShell script
    result = session.run_ps(ps_script)

    if result.status_code == 0:
        return json.loads(result.std_out.decode('utf-8'))
    else:
        raise Exception(f"Failed to fetch VMs: {result.std_err.decode('utf-8')}")


def apply_filters(vms, filters):
    filtered_vms = []

    for vm in vms:
        include_vm = True
        for filter_str in filters:
            if not eval(filter_str, {}, vm):
                include_vm = False
                break
        if include_vm:
            #print(vm['Name'])
            filtered_vms.append(vm)

    return filtered_vms


def generate_inventory():
    # Configuration (replace with your Windows host details)
    windows_host = os.getenv("HYPERV_HOST")
    username = os.getenv("HYPERV_USERNAME")
    password = os.getenv("HYPERV_PASSWORD")

    filters = ast.literal_eval(os.getenv("filters", "['State == \"Running\"']"))
    groups = ast.literal_eval(os.getenv("groups", "{'hyperv_vms': 'True'}"))

    # Fetch VM details
    vms = get_hyperv_vms(windows_host, username, password)

    # Apply filters
    vms = apply_filters(vms, filters)

    # Initialize inventory
    inventory = empty_inventory()

    # Initialize groups
    for group_name in groups:
        inventory[group_name] = {"hosts": []}

    # Populate inventory with VMs
    for vm in vms:

        # Add host variables
        inventory["_meta"]["hostvars"][vm["Name"]] = {
            "ansible_host": vm["Name"],
            "hyperv_host": vm["ComputerName"],
            "vm_state": vm["State"],
            "vm_vmid": vm["VMId"]
        }

        # Add host to group
        for group_name, group_condition in groups.items():
            if eval(group_condition, {}, vm):
                inventory[group_name]["hosts"].append(vm["Name"])

    return inventory


def main():
    parser = argparse.ArgumentParser(description="Ansible Hyper-V Inventory Script")
    parser.add_argument('--list', action='store_true', help='List all hosts')
    parser.add_argument('--host', help='Get details for a specific host')
    args = parser.parse_args()

    if args.list:
        print(json.dumps(generate_inventory(), indent=2))
    elif args.host:
        print(json.dumps(empty_inventory(), indent=2))
    else:
        print(json.dumps(empty_inventory(), indent=2))


if __name__ == "__main__":
    main()
