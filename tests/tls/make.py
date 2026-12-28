"""Makes the certificates of this folder, which the suites' own TLS servers show (harness.serve(cert=...)).

    python -X utf8 tests/tls/make.py            # needs the package `cryptography`

root.pem is the authority a check tells the read to trust. The others are for 127.0.0.1 and localhost: good (the root's),
expired, otherhost (made out to other.test), unknown (signed by itself). They are valid to 2126, `expired` aside. key.pem
is the key of them all; it guards nothing: tools/leak_scan.py reports it as a private key, and that is no leak. The root's own key is not kept.
"""
import datetime
import ipaddress
import os

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

HERE = os.path.dirname(os.path.abspath(__file__))
HERE_NAMES = [x509.IPAddress(ipaddress.ip_address("127.0.0.1")), x509.DNSName("localhost")]


def name(cn):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])


def certificate(cn, key, issuer, issuer_key, names=(), ca=False, year=2026, days=36500):
    start = datetime.datetime(year, 1, 1)
    b = (x509.CertificateBuilder().subject_name(name(cn)).issuer_name(name(issuer)).public_key(key.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(start)
         .not_valid_after(start + datetime.timedelta(days=days))
         .add_extension(x509.BasicConstraints(ca=ca, path_length=None), critical=True))
    if names:
        b = b.add_extension(x509.SubjectAlternativeName(names), critical=False)
    return b.sign(issuer_key, hashes.SHA256()).public_bytes(serialization.Encoding.PEM)


def write(file, data):
    with open(os.path.join(HERE, file), "wb") as fh:
        fh.write(data)


def main():
    root, issuer = ec.generate_private_key(ec.SECP256R1()), "read-page test root"
    write("root.pem", certificate(issuer, root, issuer, root, ca=True))
    key = ec.generate_private_key(ec.SECP256R1())
    write("key.pem", key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                       serialization.NoEncryption()))
    for file, more in (("good", {}), ("expired", {"year": 2020, "days": 10}),
                       ("otherhost", {"names": [x509.DNSName("other.test")]}), ("unknown", None)):
        write(file + ".pem", certificate(file, key, file, key, HERE_NAMES) if more is None else
              certificate(file, key, issuer, root, **dict({"names": HERE_NAMES}, **more)))


if __name__ == "__main__":
    main()
