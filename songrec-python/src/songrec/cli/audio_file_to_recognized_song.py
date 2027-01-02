#!/usr/bin/env python3
# -*- encoding: Utf-8 -*-
from os.path import dirname, realpath
from argparse import ArgumentParser
from json import dumps

SCRIPT_DIR = dirname(realpath(__file__))
MODULE_DIR = dirname(realpath(SCRIPT_DIR))
SRC_DIR = dirname(realpath(MODULE_DIR))

import sys

sys.path.append(SRC_DIR)

from songrec.fingerprinting.communication import recognize_song_from_signature
from songrec.fingerprinting.signature_format import DecodedMessage
from songrec.fingerprinting.algorithm import SignatureGenerator

"""
    Sample usage: uv run ./audio_file_to_fingerprint.py ../tests/stupeflip.wav
"""


def main():
    args = ArgumentParser(
        description='Generate a Shazam fingerprint from a '
        + "sound file, perform song recognition towards Shazam's servers and "
        + 'print obtained information to the standard output.'
    )

    args.add_argument('input_file', help='The .WAV or .MP3 file to recognize.')

    args = args.parse_args()

    signature: DecodedMessage = SignatureGenerator.make_signature_from_file(
        args.input_file
    )

    results = recognize_song_from_signature(signature)

    print(dumps(results, indent=4, ensure_ascii=False))


if __name__ == '__main__':
    main()
