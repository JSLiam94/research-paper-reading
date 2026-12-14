#!/usr/bin/env python3
"""Portable names for literature artifacts. Does not mutate files."""
import argparse
import hashlib
import re
import unicodedata
from datetime import date


def clean(value):
    value = unicodedata.normalize('NFC', str(value))
    value = re.sub(r'[\x00-\x1f\x7f<>:"/\\|?*：]', '-', value)
    value = re.sub(r'\s+', ' ', value).strip(' .-')
    value = re.sub(r'-{2,}', '-', value)
    if not value:
        raise ValueError('Empty filename component')
    if re.fullmatch(r'(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?', value, re.I):
        value = '_' + value
    return value


def bounded(value, limit=240):
    if len(value.encode('utf-8')) <= limit:
        return value
    suffix = '-' + hashlib.sha256(value.encode()).hexdigest()[:10]
    budget = limit - len(suffix)
    prefix = value.encode()[:budget].decode('utf-8', errors='ignore').rstrip(' .-')
    return prefix + suffix


def paper_name(venue, year, author, institution, title, extension='pdf', *, order, topic, number_width=2):
    if not re.fullmatch(r'\d{4}', str(year)):
        raise ValueError('Year must contain four digits')
    if extension not in ('pdf', 'docx'):
        raise ValueError('Only pdf or docx supported')
    order = int(order)
    number_width = int(number_width)
    if order < 1 or number_width < 2:
        raise ValueError('Order must be positive and number width at least two')
    prefix = f'{order:0{number_width}d}-{clean(topic)}-[{clean(venue)}-{year}]{clean(author)}-{clean(institution)}-'
    if len(prefix.encode('utf-8')) > 200:
        raise ValueError('Shorten topic, author or institution to leave room for the title')
    # Both extensions share the stem budget of the longer .docx suffix.
    return bounded(prefix + clean(title), 235) + '.' + extension


def daily_name(day, theme):
    date.fromisoformat(day)
    return bounded(day + '-' + clean(theme), 160)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='command', required=True)
    p = sub.add_parser('paper')
    for key in ('venue', 'year', 'author', 'institution', 'title'):
        p.add_argument('--' + key, required=True)
    p.add_argument('--order', type=int, required=True)
    p.add_argument('--topic', required=True)
    p.add_argument('--number-width', type=int, default=2)
    p.add_argument('--extension', choices=['pdf', 'docx'], default='pdf')
    d = sub.add_parser('day'); d.add_argument('--date', required=True); d.add_argument('--theme', required=True)
    args = vars(ap.parse_args()); command = args.pop('command')
    if command == 'paper': print(paper_name(**args))
    else: print(daily_name(args['date'], args['theme']))
