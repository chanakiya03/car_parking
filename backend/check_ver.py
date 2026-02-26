import razorpay
import os

with open("version_check.txt", "w") as f:
    f.write(f"VERSION: {razorpay.__version__}\n")
    client = razorpay.Client(auth=("test", "test"))
    f.write(f"HAS_QR: {hasattr(client, 'qr_code')}\n")
    if hasattr(client, 'qr_code'):
        f.write(f"METHODS: {dir(client.qr_code)}\n")
