"""
Setup LiveKit SIP Outbound Trunk for Vobiz.

Usage:
  python setup_trunk.py --list          List existing outbound trunks (get trunk IDs)
  python setup_trunk.py --create       Create a new trunk from .env and print OUTBOUND_TRUNK_ID
  python setup_trunk.py                Update existing trunk (requires OUTBOUND_TRUNK_ID in .env)
"""
import argparse
import asyncio
import os
from dotenv import load_dotenv
from livekit import api

load_dotenv(".env")


async def list_trunks(lkapi: api.LiveKitAPI):
    """List all outbound SIP trunks and print their IDs."""
    sip = lkapi.sip
    try:
        resp = await sip.list_outbound_trunk(api.ListSIPOutboundTrunkRequest())
        items = getattr(resp, "items", None) or []
        if not items:
            print("No outbound trunks found. Create one with: python setup_trunk.py --create")
            return
        print("Outbound trunks (add OUTBOUND_TRUNK_ID to .env):\n")
        for t in items:
            tid = getattr(t, "sip_trunk_id", None) or ""
            name = getattr(t, "name", None) or ""
            addr = getattr(t, "address", None) or ""
            print(f"  OUTBOUND_TRUNK_ID={tid}")
            if name:
                print(f"    name: {name}")
            if addr:
                print(f"    address: {addr}")
            print()
    except Exception as e:
        print(f"Failed to list trunks: {e}")


async def create_trunk(lkapi: api.LiveKitAPI):
    """Create a new outbound trunk from .env and print the trunk ID."""
    address = os.getenv("VOBIZ_SIP_DOMAIN")
    username = os.getenv("VOBIZ_USERNAME")
    password = os.getenv("VOBIZ_PASSWORD")
    number = os.getenv("VOBIZ_OUTBOUND_NUMBER")

    if not address or not username or not password:
        print("Error: Set VOBIZ_SIP_DOMAIN, VOBIZ_USERNAME, and VOBIZ_PASSWORD in .env")
        return

    trunk_info = api.SIPOutboundTrunkInfo(
        name="Vobiz Outbound",
        address=address,
        auth_username=username,
        auth_password=password,
        numbers=[number] if number else [],
    )
    req = api.CreateSIPOutboundTrunkRequest(trunk=trunk_info)
    sip = lkapi.sip
    try:
        created = await sip.create_outbound_trunk(req)
        tid = getattr(created, "sip_trunk_id", None)
        if not tid:
            print("Created trunk but could not read sip_trunk_id from response.")
            return
        print("Created outbound SIP trunk successfully!\n")
        print("Add this to your .env file:\n")
        print(f"  OUTBOUND_TRUNK_ID={tid}\n")
        print("Then run 'python setup_trunk.py' (no args) to update the trunk with your Vobiz credentials.")
    except Exception as e:
        print(f"Failed to create trunk: {e}")


async def update_trunk(lkapi: api.LiveKitAPI):
    """Update an existing trunk (OUTBOUND_TRUNK_ID must be in .env)."""
    trunk_id = os.getenv("OUTBOUND_TRUNK_ID")
    address = os.getenv("VOBIZ_SIP_DOMAIN")
    username = os.getenv("VOBIZ_USERNAME")
    password = os.getenv("VOBIZ_PASSWORD")
    number = os.getenv("VOBIZ_OUTBOUND_NUMBER")

    if not trunk_id:
        print("Error: OUTBOUND_TRUNK_ID not found in .env")
        print("  Run: python setup_trunk.py --create   to create a trunk and get an ID.")
        print("  Or add OUTBOUND_TRUNK_ID=ST_xxx to .env (get ID from LiveKit Cloud or --list).")
        return

    print(f"Updating SIP Trunk: {trunk_id}")
    print(f"  Address: {address}")
    print(f"  Username: {username}")
    print(f"  Numbers: [{number}]")

    try:
        await lkapi.sip.update_outbound_trunk_fields(
            trunk_id,
            address=address,
            auth_username=username,
            auth_password=password,
            numbers=[number] if number else [],
        )
        print("\nSIP Trunk updated successfully!")
    except Exception as e:
        print(f"\nFailed to update trunk: {e}")


async def main():
    parser = argparse.ArgumentParser(description="Setup LiveKit SIP outbound trunk for Vobiz")
    parser.add_argument("--list", action="store_true", help="List outbound trunks and their IDs")
    parser.add_argument("--create", action="store_true", help="Create a new outbound trunk from .env")
    args = parser.parse_args()

    lkapi = api.LiveKitAPI()
    try:
        if args.list:
            await list_trunks(lkapi)
        elif args.create:
            await create_trunk(lkapi)
        else:
            await update_trunk(lkapi)
    finally:
        await lkapi.aclose()


if __name__ == "__main__":
    asyncio.run(main())
