#!/usr/bin/env python3
"""Local QR code generator.

Examples:
    # Save a PNG file
    python3 qr_generator.py "https://example.com" -o example.png

    # Save an SVG file
    python3 qr_generator.py "hello world" -o hello.svg

    # Print the QR code in the terminal (no output file)
    python3 qr_generator.py "hello world"

Requires: pip install -r requirements.txt
"""

import argparse
import sys


def build_qr(text: str, error: str, border: int, box_size: int):
    import qrcode
    from qrcode.constants import (
        ERROR_CORRECT_H,
        ERROR_CORRECT_L,
        ERROR_CORRECT_M,
        ERROR_CORRECT_Q,
    )

    levels = {"L": ERROR_CORRECT_L, "M": ERROR_CORRECT_M,
              "Q": ERROR_CORRECT_Q, "H": ERROR_CORRECT_H}
    qr = qrcode.QRCode(
        version=None,  # pick the smallest version that fits the data
        error_correction=levels[error],
        box_size=box_size,
        border=border,
    )
    qr.add_data(text)
    qr.make(fit=True)
    return qr


def save_image(qr, path: str, fill: str, back: str) -> None:
    if path.lower().endswith(".svg"):
        import qrcode.image.svg

        img = qr.make_image(image_factory=qrcode.image.svg.SvgPathImage)
    else:
        img = qr.make_image(fill_color=fill, back_color=back)
    img.save(path)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Generate a QR code locally.")
    parser.add_argument("text", help="text or URL to encode")
    parser.add_argument("-o", "--output",
                        help="output file (.png or .svg). Omit to print in the terminal.")
    parser.add_argument("-e", "--error", choices=["L", "M", "Q", "H"], default="M",
                        help="error correction level (default: M)")
    parser.add_argument("-b", "--border", type=int, default=4,
                        help="quiet-zone border in modules (default: 4)")
    parser.add_argument("-s", "--size", type=int, default=10,
                        help="pixels per module for PNG output (default: 10)")
    parser.add_argument("--fill", default="black", help="PNG foreground colour")
    parser.add_argument("--back", default="white", help="PNG background colour")
    args = parser.parse_args(argv)

    try:
        qr = build_qr(args.text, args.error, args.border, args.size)
    except ImportError:
        print("Missing dependency. Run: pip install -r requirements.txt", file=sys.stderr)
        return 1
    except Exception as exc:  # e.g. data too long for any QR version
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.output:
        save_image(qr, args.output, args.fill, args.back)
        print(f"Saved QR code to {args.output}")
    else:
        qr.print_ascii(invert=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
