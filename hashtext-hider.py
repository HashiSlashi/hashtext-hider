#!/usr/bin/env python3
"""
hashtext-hider.py — Hide and extract secret messages inside PNG images
using LSB (Least Significant Bit) steganography.

Works on Linux, macOS, and Windows (Python 3.6+).
Supports encryption with a password for extra security.
"""

import hashlib
import os
import platform
import struct
import sys
import subprocess

try:
    from PIL import Image
except ImportError:
    Image = None

__version__ = "1.0.0"


# ────────────────────────────────────────────────────────────
#  Helpers
# ────────────────────────────────────────────────────────────

def _color(text: str, code: str) -> str:
    if sys.stdout.isatty():
        return f"{code}{text}\033[0m"
    return text


def green(text: str) -> str:
    return _color(text, "\033[92m")

def yellow(text: str) -> str:
    return _color(text, "\033[93m")

def red(text: str) -> str:
    return _color(text, "\033[91m")

def cyan(text: str) -> str:
    return _color(text, "\033[96m")

def bold(text: str) -> str:
    return _color(text, "\033[1m")

def clear_screen():
    """Clear the terminal screen."""
    command = 'cls' if platform.system().lower() == 'windows' else 'clear'
    subprocess.call(command, shell=True)


def get_input(prompt: str, required: bool = True) -> str:
    """Get user input with optional validation."""
    while True:
        value = input(prompt).strip()
        if required and not value:
            print(red("  ⚠  This field is required!"))
            continue
        return value


def get_yes_no(prompt: str) -> bool:
    """Get yes/no answer from user."""
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ['y', 'yes']:
            return True
        elif answer in ['n', 'no']:
            return False
        else:
            print(red("  ⚠  Please enter y or n"))


# ────────────────────────────────────────────────────────────
#  Encryption helpers (XOR-based with derived key)
# ────────────────────────────────────────────────────────────

def _derive_key(password: str, salt: bytes) -> bytes:
    """Derive a key from password + salt using SHA-256 (simple KDF)."""
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100000, dklen=32)


def _xor_encrypt(data: bytes, key: bytes) -> bytes:
    """XOR encrypt/decrypt data with repeating key."""
    return bytes(data[i] ^ key[i % len(key)] for i in range(len(data)))


# ────────────────────────────────────────────────────────────
#  LSB Steganography — Core
# ────────────────────────────────────────────────────────────

HEADER_MAGIC = b"STEG1"        # 5-byte magic identifier
HEADER_FMT = "!5s I"           # magic + 4-byte payload length
HEADER_SIZE = struct.calcsize(HEADER_FMT)  # 9 bytes


def _max_payload_bits(pixel_count: int) -> int:
    """
    Each pixel has 3 channels (R, G, B). Alpha channel (RGBA) is skipped
    to avoid visual artifacts. We use 1 LSB per color channel.
    """
    return pixel_count * 3  # R, G, B only


def _encode_lsb(pixels: list, data: bytes) -> list:
    """
    Encode data bytes into the LSBs of pixel RGB values.
    Modifies pixels in-place and returns them.
    """
    data_bits = []
    for byte in data:
        for bit in range(7, -1, -1):
            data_bits.append((byte >> bit) & 1)

    bit_idx = 0
    for pixel in pixels:
        # Only modify R, G, B — skip A (index 3) if it exists
        for channel in range(3):  # R=0, G=1, B=2
            if bit_idx < len(data_bits):
                # Clear LSB, then set it to our data bit
                pixel[channel] = (pixel[channel] & 0xFE) | data_bits[bit_idx]
                bit_idx += 1
            else:
                break
        if bit_idx >= len(data_bits):
            break

    if bit_idx < len(data_bits):
        raise ValueError(
            f"Image too small! Need {len(data_bits)} bits, "
            f"only encoded {bit_idx}."
        )

    return pixels


def _decode_lsb(pixels: list, num_bytes: int) -> bytes:
    """Extract *num_bytes* from pixel LSBs."""
    bits = []
    count = 0
    bytes_needed = num_bytes * 8

    for pixel in pixels:
        for channel in range(3):
            if count >= bytes_needed:
                break
            bits.append(pixel[channel] & 1)
            count += 1
        if count >= bytes_needed:
            break

    if len(bits) < bytes_needed:
        raise ValueError(
            f"Image corrupted or too small: needed {bytes_needed} bits, "
            f"found {len(bits)}."
        )

    result = bytearray()
    for i in range(0, len(bits), 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | bits[i + j]
        result.append(byte)

    return bytes(result)


# ────────────────────────────────────────────────────────────
#  Embed
# ────────────────────────────────────────────────────────────

def embed_interactive() -> None:
    """Interactive embedding process."""
    print()
    print(cyan("╔══════════════════════════════════════════╗"))
    print(cyan("║         Embed Message Wizard            ║"))
    print(cyan("╚══════════════════════════════════════════╝"))
    print()

    if Image is None:
        print(red("✗ Pillow library required. Install: pip install Pillow"))
        input("\nPress Enter to continue...")
        return

    # Get input image
    while True:
        input_image = get_input("📁 Enter input image path: ")
        if not os.path.isfile(input_image):
            print(red(f"  ✗ File not found: {input_image}"))
            continue
        if not input_image.lower().endswith('.png'):
            print(yellow("  ⚠  Warning: PNG format recommended for lossless steganography"))
            if not get_yes_no("  Continue anyway?"):
                continue
        break

    # Get message
    print()
    print(yellow("  Enter your secret message (press Ctrl+D or Ctrl+Z then Enter when done):"))
    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass
    
    message = "\n".join(lines).strip()
    if not message:
        print(red("  ✗ Message cannot be empty!"))
        input("\nPress Enter to continue...")
        return

    # Get output image
    print()
    output_image = get_input("📁 Enter output image path (must end with .png): ")
    if not output_image.lower().endswith('.png'):
        output_image += '.png'
    
    # Check output directory
    output_dir = os.path.dirname(output_image)
    if output_dir and not os.path.exists(output_dir):
        print(red(f"  ✗ Output directory does not exist: {output_dir}"))
        input("\nPress Enter to continue...")
        return
    
    if os.path.isfile(output_image):
        if not get_yes_no(f"  ⚠  {output_image} already exists. Overwrite?"):
            print(yellow("  Operation cancelled."))
            input("\nPress Enter to continue...")
            return

    # Ask for password
    print()
    use_password = get_yes_no("🔐 Do you want to password protect the message?")
    password = None
    if use_password:
        while True:
            password = get_input("  Enter password: ", required=True)
            confirm = get_input("  Confirm password: ", required=True)
            if password == confirm:
                break
            else:
                print(red("  ✗ Passwords don't match!"))

    # Process embedding
    print()
    print(cyan("  ⏳ Processing..."))
    print()
    
    try:
        # Load image
        img = Image.open(input_image)
        img = img.convert("RGB")
        width, height = img.size
        pixels = list(img.getdata())
        pixel_list = [list(p) for p in pixels]

        total_pixels = len(pixel_list)
        max_bits = _max_payload_bits(total_pixels)
        max_bytes = (max_bits // 8) - HEADER_SIZE

        print(f"  Image size:      {width}×{height} = {total_pixels} pixels")
        print(f"  Max payload:     ~{max_bytes:,} bytes")
        print()

        # Prepare payload
        payload = message.encode("utf-8")

        if password:
            if not password.strip():
                raise ValueError("Password cannot be empty")
            salt = os.urandom(16)
            key = _derive_key(password, salt)
            encrypted_payload = _xor_encrypt(payload, key)
            payload_bytes = salt + encrypted_payload
            print(cyan("  🔐 Encryption enabled"))
        else:
            payload_bytes = payload
            print(yellow("  ⚠  No password — message stored in plaintext"))

        # Header
        header = struct.pack(HEADER_FMT, HEADER_MAGIC, len(payload_bytes))
        full_data = header + payload_bytes

        # Validate size
        needed_bits = len(full_data) * 8
        if needed_bits > max_bits:
            print(red(f"✗ Payload too large! Need {needed_bits} bits, max is {max_bits} bits"))
            print(f"  Message size:     {len(payload)} bytes")
            print(f"  Overhead:         {HEADER_SIZE + (16 if password else 0)} bytes")
            input("\nPress Enter to continue...")
            return

        # Encode
        pixel_list = _encode_lsb(pixel_list, full_data)

        # Reconstruct image
        encoded_tuples = [tuple(p) for p in pixel_list]
        new_img = Image.new("RGB", (width, height))
        new_img.putdata(encoded_tuples)
        new_img.save(output_image, "PNG")

        print(green(f"  ✅  Message hidden successfully!"))
        print(f"  📁  Output:   {output_image}")
        print(f"  📏  Payload:  {len(payload)} bytes → {len(full_data)} bytes")
        
    except Exception as e:
        print(red(f"  ✗ Error: {e}"))
    
    print()
    input("Press Enter to continue...")


# ────────────────────────────────────────────────────────────
#  Extract
# ────────────────────────────────────────────────────────────

def extract_interactive() -> None:
    """Interactive extraction process."""
    print()
    print(cyan("╔══════════════════════════════════════════╗"))
    print(cyan("║         Extract Message Wizard          ║"))
    print(cyan("╚══════════════════════════════════════════╝"))
    print()

    if Image is None:
        print(red("✗ Pillow library required. Install: pip install Pillow"))
        input("\nPress Enter to continue...")
        return

    # Get input image
    while True:
        input_image = get_input("📁 Enter image path with hidden message: ")
        if not os.path.isfile(input_image):
            print(red(f"  ✗ File not found: {input_image}"))
            continue
        if not input_image.lower().endswith('.png'):
            print(yellow("  ⚠  Warning: PNG format recommended"))
        break

    # Ask for password
    print()
    use_password = get_yes_no("🔐 Was the message password protected?")
    password = None
    if use_password:
        password = get_input("  Enter password: ", required=True)

    # Process extraction
    print()
    print(cyan("  ⏳ Processing..."))
    print()
    
    try:
        # Load image
        img = Image.open(input_image)
        img = img.convert("RGB")
        width, height = img.size
        pixels = list(img.getdata())
        pixel_list = [list(p) for p in pixels]

        total_pixels = len(pixel_list)
        max_bits = _max_payload_bits(total_pixels)
        max_bytes = max_bits // 8

        print(f"  Image size:   {width}×{height} = {total_pixels} pixels")
        print()

        # Read header
        header_bytes = _decode_lsb(pixel_list, HEADER_SIZE)
        magic, payload_len = struct.unpack(HEADER_FMT, header_bytes)

        if magic != HEADER_MAGIC:
            print(red("✗ No valid steganographic header found in this image."))
            input("\nPress Enter to continue...")
            return

        # Validate payload length
        if payload_len <= 0 or payload_len > max_bytes - HEADER_SIZE:
            print(red(f"✗ Invalid payload length: {payload_len} bytes"))
            input("\nPress Enter to continue...")
            return

        total_needed = HEADER_SIZE + payload_len
        if total_needed * 8 > max_bits:
            print(red(f"✗ Header claims payload of {payload_len} bytes, but image is too small"))
            input("\nPress Enter to continue...")
            return

        # Read payload
        full_data = _decode_lsb(pixel_list, total_needed)
        payload_bytes = full_data[HEADER_SIZE:]

        # Decrypt if password provided
        if password:
            if payload_len < 16:
                print(red("✗ Payload too small to contain salt + encrypted data."))
                input("\nPress Enter to continue...")
                return
            salt = payload_bytes[:16]
            encrypted = payload_bytes[16:]
            key = _derive_key(password, salt)
            decrypted = _xor_encrypt(encrypted, key)
            result = decrypted
        else:
            result = payload_bytes

        # Decode UTF-8
        try:
            message = result.decode("utf-8")
        except UnicodeDecodeError:
            print(red("✗ Failed to decode message as UTF-8."))
            if not password:
                print(yellow("  💡  The message might be encrypted. Try again with password."))
            else:
                print(yellow("  💡  Wrong password? The message couldn't be decoded."))
            input("\nPress Enter to continue...")
            return

        print(green(f"  ✅  Message extracted successfully!"))
        print(f"  📏  Length:    {len(message)} characters")
        print()
        print(green(f"  📨  Message:"))
        print(green(f"  ┌{'─' * 60}┐"))
        for line in message.split("\n"):
            print(green(f"  │ {line:<58} │"))
        print(green(f"  └{'─' * 60}┘"))
        
        # Option to save to file
        print()
        if get_yes_no("  💾 Save message to file?"):
            filename = get_input("  Enter filename: ", required=True)
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(message)
                print(green(f"  ✅ Message saved to {filename}"))
            except Exception as e:
                print(red(f"  ✗ Failed to save: {e}"))
        
    except Exception as e:
        print(red(f"  ✗ Error: {e}"))
    
    print()
    input("Press Enter to continue...")


# ────────────────────────────────────────────────────────────
#  Analyze
# ────────────────────────────────────────────────────────────

def analyze_interactive() -> None:
    """Interactive analysis process."""
    print()
    print(cyan("╔══════════════════════════════════════════╗"))
    print(cyan("║           Analyze Image Wizard          ║"))
    print(cyan("╚══════════════════════════════════════════╝"))
    print()

    if Image is None:
        print(red("✗ Pillow library required. Install: pip install Pillow"))
        input("\nPress Enter to continue...")
        return

    # Get input image
    while True:
        input_image = get_input("📁 Enter image path to analyze: ")
        if not os.path.isfile(input_image):
            print(red(f"  ✗ File not found: {input_image}"))
            continue
        break

    print()
    print(cyan("  ⏳ Analyzing..."))
    print()
    
    try:
        img = Image.open(input_image)
        img = img.convert("RGB")
        width, height = img.size
        pixels = list(img.getdata())
        pixel_list = [list(p) for p in pixels]
        total_pixels = len(pixel_list)

        # Read header if present
        try:
            header_bytes = _decode_lsb(pixel_list, HEADER_SIZE)
            has_header = False
            payload_size = 0
            magic, payload_len = struct.unpack(HEADER_FMT, header_bytes)
            if magic == HEADER_MAGIC:
                has_header = True
                payload_size = payload_len
        except Exception:
            has_header = False
            payload_size = 0

        # LSB distribution analysis
        lsb_zeros = 0
        lsb_ones = 0
        for pixel in pixel_list:
            for c in range(3):
                if pixel[c] & 1:
                    lsb_ones += 1
                else:
                    lsb_zeros += 1

        total_lsb = lsb_zeros + lsb_ones
        ratio = lsb_ones / total_lsb if total_lsb else 0.5

        print(cyan("╔═══════════════════════════════════════════════════╗"))
        print(cyan("║              Steganalysis Report                 ║"))
        print(cyan("╚═══════════════════════════════════════════════════╝"))
        print()
        print(f"  File:         {input_image}")
        print(f"  Dimensions:   {width}×{height}")
        print(f"  Pixels:       {total_pixels:,}")
        print(f"  Capacity:     {_max_payload_bits(total_pixels) // 8:,} bytes")
        print()
        print(f"  LSB 1-bits:   {lsb_ones:,}  ({100 * ratio:.1f}%)")
        print(f"  LSB 0-bits:   {lsb_zeros:,}  ({100 * (1 - ratio):.1f}%)")
        print(f"  Expected:     ~50% if no hidden data")
        print()

        if has_header:
            print(green(f"  🔍  STEGO HEADER DETECTED!"))
            print(green(f"  📦  Hidden payload: ~{payload_size:,} bytes"))
            total_bytes = HEADER_SIZE + payload_size
            used_bits = total_bytes * 8
            max_bits = _max_payload_bits(total_pixels)
            pct = 100 * used_bits // max_bits
            print(green(f"  📊  Capacity used: {used_bits} / {max_bits} bits ({pct}%)"))
        else:
            if abs(ratio - 0.5) > 0.05:
                print(yellow(f"  ⚠  LSB bias detected ({100*ratio:.1f}% ones). May contain hidden data."))
            else:
                print(cyan("  ✅  No stego header found. Distribution looks natural."))
        
    except Exception as e:
        print(red(f"  ✗ Error: {e}"))
    
    print()
    input("Press Enter to continue...")


# ────────────────────────────────────────────────────────────
#  Banner & Main Menu
# ────────────────────────────────────────────────────────────

def print_banner() -> None:
    """Display the tool's ASCII art banner."""
    banner = """
██╗  ██╗ █████╗ ███████╗██╗  ██╗██╗███████╗██╗      █████╗ ███████╗██╗  ██╗██╗
██║  ██║██╔══██╗██╔════╝██║  ██║██║██╔════╝██║     ██╔══██╗██╔════╝██║  ██║██║
███████║███████║███████╗███████║██║███████╗██║     ███████║███████╗███████║██║
██╔══██║██╔══██║╚════██║██╔══██║██║╚════██║██║     ██╔══██║╚════██║██╔══██║██║
██║  ██║██║  ██║███████║██║  ██║██║███████║███████╗██║  ██║███████║██║  ██║██║
╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝╚══════╝╚══════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝
    """
    print(cyan(banner))
    print(cyan(f"  {'═' * 57}"))
    print(cyan(f"     HashText-Hider - LSB Image Steganography v{__version__}"))
    print(cyan(f"  {'═' * 57}"))
    print()


def main_menu() -> None:
    """Display the main interactive menu."""
    while True:
        clear_screen()
        print_banner()
        
        print(f"  OS:  {platform.system()} {platform.release()}")
        print()
        print(cyan("  ┌─────────────────────────────────────────┐"))
        print(cyan("  │           MAIN MENU                     │"))
        print(cyan("  ├─────────────────────────────────────────┤"))
        print(green("  │  1. Embed                               │"))
        print(cyan("  │     Hide a message inside an image      │"))
        print(green("  │  2. Extract                             │"))
        print(cyan("  │     Extract a hidden message            │"))
        print(green("  │  3. Analyze                            │"))
        print(cyan("  │     Analyze image for hidden data       │"))
        print(cyan("  │                                         │"))
        print(red("  │  0. Exit                                │"))
        print(cyan("  └─────────────────────────────────────────┘"))
        print()
        
        choice = input("  👉 Select option: ").strip()
        
        if choice == "1":
            embed_interactive()
        elif choice == "2":
            extract_interactive()
        elif choice == "3":
            analyze_interactive()
        elif choice == "0":
            print()
            print(green("  Thank you for using HashText-Hider! Goodbye! 👋"))
            print()
            sys.exit(0)
        else:
            print(red("  ✗ Invalid option! Please choose 0, 1, 2, or 3"))
            input("\nPress Enter to continue...")


def main() -> None:
    """Main entry point."""
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n")
        print(yellow("  ⚠  Interrupted by user"))
        print(green("  Thank you for using HashText-Hider! Goodbye! 👋"))
        print()
        sys.exit(0)


if __name__ == "__main__":
    main()