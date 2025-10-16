#!/usr/bin/env python3

"""
Vincent Son, August 29, 2025.

a simple network troubleshooting script that tests:
- local connectivity (ping the default gateway)
- remote connectivity (ping a remote IP address)
- DNS resolution (ping a domain name)

The constants will be used to test connectivity except for the gateway IP address,
which will be dynamically obtained from the system.

The user will be presented with a menu to choose which test to run.
"""
# Set chmod 755 to this script.

import subprocess

# Network test constants.
REMOTE_IP = "129.21.3.17"
DNS_URL = "www.google.com"

# Subprocess config.
SUBPROCESS_ARGS = {
    'capture_output': True,
    'text': True
}


def main():
    # Menu options. Each option is a tuple of description and some action.
    # the action can be a function, string, or anything else that switch-case can handle.
    options = [
        ("Display the default gateway IP address", get_gateway),
        ("Test Local Connectivity", test_local),
        ("Test Remote Connectivity", test_remote),
        ("Test DNS Resolution", test_dns),
        ("Exit/quit the script", "quit"),
    ]
    while True:
        clear()
        option = get_options(options)
        clear()
        option_action = options[option][1]

        if options[option][1] is "quit":
            print("Exiting the program. Goodbye!")
            break
        else:
            print(option_action())  # Call the function.
        input("\nPress Enter to continue...")


# Helper functions.
def clear():
    subprocess.run(["clear"])


def print_banner():
    print(
        "\t****************************\n" +
        "\t**Ping Test Troubleshooter**\n" +
        "\t****************************\n"
    )


# Print and get the selected option from a user.
def get_options(options):
    """
    Print the menu and and return valid user input.
    Args:
        options (list): List of options to display.
    Returns:
        int: Index of the selected option in the options list.
    """
    # Continue until user input valid option.
    while True:
        # Print the menu.
        print_banner()
        print("Enter selection:\n")

        for index, option in enumerate(options):
            # If option is a tuple, get the first element.
            # Otherwise, using option[0] when tuple only have 1 element will
            # appears as string, thus printing only the first character.
            if isinstance(option, tuple):
                option = option[0]
            print(f"\t{index + 1}. {option}")

        user_input = input(f"\nPlease enter a number (1-{len(options)}): ")

        # Validate user input.
        try:
            opt_num = int(user_input)
            if opt_num < 1 or opt_num > len(options):
                raise ValueError
            else:
                return opt_num - 1
        except ValueError:
            print("\nInvalid input. Please enter a valid number.")
            input("\nPress Enter to continue...")
            clear()


# Dynamically get the gateway IP address.
def get_gateway(only_address=False):
    """
    Parse the output of "ip r" to get the default gateway IP address.
    Args:
        only_address (bool): If True, returns only the IP address, 
        otherwise returns a message.
    Returns:
        str: Gateway IP address or status message.
        None: If gateway is not found and only_address=True.
    """

    # If gateway not found, return None.
    gateway = None
    result = subprocess.run(["ip", "r"], **SUBPROCESS_ARGS)
    for line in result.stdout.splitlines():
        line_split = line.split()
        if len(line_split) >= 3 and line_split[0] == "default" and line_split[1] == "via":
            gateway = line_split[2]
            if only_address:
                return gateway
            elif gateway is not None:
                return "The gateway is " + gateway
    return "Gateway not found."


# Test for connectivity and return packet loss percentage.
def ping_packet_loss(ping_command):
    result = subprocess.run(ping_command, **SUBPROCESS_ARGS)
    # Parse the output to get packet loss percentage.
    result = result.stdout.splitlines()[-2].split(",")[2].split()[0]
    return result


# Test gateway connectivity.
def test_local():
    gateway_address = get_gateway(only_address=True)
    if gateway_address is None:
        return "Gateway not found. Cannot perform local connectivity test."
    print(f"Testing local connectivity {gateway_address}...")
    ping_command = ["ping", "-c", "4", gateway_address]
    result = ping_packet_loss(ping_command)
    if result == "0%":
        return "Local connectivity test passed."
    else:
        return "Local connectivity test failed."


# Test remote connectivity.
def test_remote():
    print(f"Testing remote connectivity ({REMOTE_IP})...")
    ping_command = ["ping", "-c", "4", REMOTE_IP]
    result = ping_packet_loss(ping_command)
    if result == "0%":
        return "Remote connectivity test passed."
    else:
        return "Remote connectivity test failed."


# Test DNS resolution.
def test_dns():
    print(f"Testing DNS resolution ({DNS_URL})...")
    ping_command = ["ping", "-c", "4", DNS_URL]
    result = ping_packet_loss(ping_command)
    if result == "0%":
        return "DNS resolution test passed."
    else:
        return "DNS resolution test failed."


if __name__ == "__main__":
    main()
