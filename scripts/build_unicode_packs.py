#!/usr/bin/env python3
"""Build categorized, chunked Unicode book packs for Maktabatullah.

Reads the extracted Maktaba Jibreel datasets from the sibling project and
writes:

  unicode_data/catalog.js
      window.MJB_UNICODE_CATALOG = {
        generated_at, source, stats,
        packs: [{ id, title, description, book_count, bytes, chunk_count,
                  chunk_bytes, default, categories }],
        books: [{ id, title, author, ..., pack, chunks: [1, 2, ...], bytes }],
        library: [ ... full 5,181-book library manifest ... ]
      }

  unicode_data/packs/<pack>/chunk-001.js ...

Each chunk is a plain JavaScript payload (works from file://, HTTP, APK and
EXE static hosting) containing a batch of books, or one part of a very large
book split by pages. Standard library only.
"""

import argparse
import gzip
import json
import os
import time
from collections import OrderedDict

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SOURCE = os.path.abspath(os.path.join(
    SCRIPT_DIR, '..', '..', 'Maktaba Jibreel Andriod Version With Books and info'))
DEFAULT_OUT = os.path.abspath(os.path.join(SCRIPT_DIR, '..', 'unicode_data'))
DEFAULT_CHUNK_MB = 8

PACK_DEFS = [
    {
        'id': 'fatawa_fiqh', 'title': 'فتاویٰ و فقہ',
        'description': 'فتاویٰ، فقہ اور اصولِ فقہ کی جامع کتب',
        'folder': 'fatawa_fiqh_dataset', 'file': 'fatawa_fiqh_books.jsonl.gz',
        'default': False,
    },
    {
        'id': 'quran', 'title': 'قرآن کریم و تفاسیر',
        'description': 'تراجم، تفاسیر اور قرآن کریم سے متعلق کتب',
        'folder': 'quran_dataset', 'file': 'quran_books.jsonl.gz',
        'default': False,
    },
    {
        'id': 'hadith', 'title': 'حدیث شریف',
        'description': 'کتبِ حدیث، تراجم اور شروح',
        'folder': 'hadith_dataset', 'file': 'hadith_books.jsonl.gz',
        'default': False,
    },
    {
        'id': 'seerah', 'title': 'سیرت',
        'description': 'سیرت النبی ﷺ، صحابہ کرام، شمائل و دلائل',
        'folder': 'seerah_dataset', 'file': 'seerah_books.jsonl.gz',
        'default': False,
    },
    {
        'id': 'aqeedah', 'title': 'عقائد و علم الکلام',
        'description': 'عقائد، کلام، آخرت اور قبر و قیامت',
        'folder': 'aqeedah_dataset', 'file': 'aqeedah_books.jsonl.gz',
        'default': True,
    },
    {
        'id': 'duas', 'title': 'دعائیں و وظائف',
        'description': 'دعائیں، اذکار، وظائف اور تعبیرِ خواب',
        'folder': 'duas_dataset', 'file': 'duas_books.jsonl.gz',
        'default': True,
    },
    {
        'id': 'lughat', 'title': 'لغات',
        'description': 'عربی و اردو لغات اور قرآنی لغات',
        'folder': 'lughat_dataset', 'file': 'lughat_books.jsonl.gz',
        'default': False,
    },
    {
        'id': 'islahi', 'title': 'اصلاحی کتب',
        'description': 'خطبات، مواعظ، ملفوظات، اخلاقیات اور تصوف',
        'folder': 'islahi_dataset', 'file': 'islahi_books.jsonl.gz',
        'default': False,
    },
    {
        'id': 'khatm_nubuwwat', 'title': 'ختمِ نبوت',
        'description': 'ختمِ نبوت، قادیانیت کے رد اور متعلقہ لٹریچر',
        'folder': 'khatm_nubuwwat_dataset', 'file': 'khatm_nubuwwat_books.jsonl.gz',
        'default': False,
    },
    {
        'id': 'periodicals', 'title': 'رسائل و جرائد',
        'description': 'ماہنامے، جرائد اور رسائل (1971ء تا 2019ء)',
        'folder': 'periodicals_dataset', 'file': 'periodicals_books.jsonl.gz',
        'default': False,
    },
    {
        'id': 'dars_nizami', 'title': 'درسِ نظامی',
        'description': 'نصابِ درسِ نظامی کی کتب و شروح',
        'folder': 'dars_nizami_dataset', 'file': 'dars_nizami_books.jsonl.gz',
        'default': False,
    },
    {
        'id': 'history', 'title': 'تاریخ و جغرافیہ',
        'description': 'تاریخ، سفرنامے اور ممالک',
        'folder': 'history_dataset', 'file': 'history_books.jsonl.gz',
        'default': False,
    },
    {
        'id': 'adab', 'title': 'زبان و ادب',
        'description': 'مکتوبات، ادب، عربی صرف و نحو اور شاعری',
        'folder': 'adab_dataset', 'file': 'adab_books.jsonl.gz',
        'default': False,
    },
    {
        'id': 'contemporary', 'title': 'فنونِ عصریہ',
        'description': 'فلکیات، طب اور کمپیوٹر سے متعلق مختصر کتب',
        'folder': 'contemporary_dataset', 'file': 'contemporary_books.jsonl.gz',
        'default': True,
    },
    {
        'id': 'arabic', 'title': 'الكتب العربية',
        'description': 'عربی اصل کتب: فقہ، تاریخ، لغت اور تفسیر',
        'folder': 'arabic_books_dataset', 'file': 'arabic_books_books.jsonl.gz',
        'default': False,
    },
]


def compact_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def json_bytes(obj):
    return len(compact_json(obj).encode('utf-8'))


def open_dataset(source_root, pack):
    folder = os.path.join(source_root, pack['folder'])
    plain = os.path.join(folder, pack['file'][:-3] if pack['file'].endswith('.gz') else pack['file'])
    if os.path.exists(plain):
        return open(plain, 'r', encoding='utf-8')
    gz = os.path.join(folder, pack['file'])
    if not os.path.exists(gz):
        alt = os.path.join(folder, pack['file'].replace('.jsonl.gz', '.jsonl'))
        if os.path.exists(alt):
            return open(alt, 'r', encoding='utf-8')
        raise FileNotFoundError(gz)
    return gzip.open(gz, 'rt', encoding='utf-8')


def open_dataset_plain(source_root, pack):
    folder = os.path.join(source_root, pack['folder'])
    candidates = [
        os.path.join(folder, pack['file'][:-3] if pack['file'].endswith('.gz') else pack['file']),
        os.path.join(folder, pack['file']),
        os.path.join(folder, pack['file'].replace('.jsonl.gz', '.jsonl')),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError(', '.join(candidates))


def iter_records(source_root, pack):
    folder = os.path.join(source_root, pack['folder'])
    plain = os.path.join(folder, pack['file'][:-3] if pack['file'].endswith('.gz') else pack['file'])
    gz = os.path.join(folder, pack['file'])
    alt = os.path.join(folder, pack['file'].replace('.jsonl.gz', '.jsonl'))
    path = plain if os.path.exists(plain) else (gz if os.path.exists(gz) else alt)
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    if path.endswith('.gz'):
        handle = gzip.open(path, 'rt', encoding='utf-8')
    else:
        handle = open(path, 'r', encoding='utf-8')
    with handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def build_catalog_book(rec, pack_id, chunks, full_bytes):
    book_id = str(rec.get('book_id') or rec.get('id') or '')
    data = OrderedDict()
    data['id'] = book_id
    data['book_id'] = book_id
    data['title'] = rec.get('title') or ''
    data['author'] = rec.get('author') or ''
    data['publisher'] = rec.get('publisher') or ''
    data['language'] = rec.get('language') or 'ur'
    data['category'] = rec.get('category') or ''
    data['category_path'] = rec.get('category_path') or []
    data['top_category'] = rec.get('top_category') or ''
    data['page_count'] = int(rec.get('page_count') or 0)
    data['total_headings'] = int(rec.get('total_headings') or 0)
    data['pdf_filename'] = rec.get('pdf_filename') or ''
    data['has_text'] = bool(rec.get('has_text'))
    data['text_length'] = int(rec.get('text_length') or 0)
    data['total_pages_with_text'] = int(rec.get('total_pages_with_text') or 0)
    data['low_text'] = data['text_length'] < 1000
    if rec.get('quran_alignment'):
        data['quran_alignment'] = rec.get('quran_alignment')
    if rec.get('text_role'):
        data['text_role'] = rec.get('text_role')
    if rec.get('ayah_count') is not None and rec.get('text_role') in ('tafsir', 'translation'):
        data['ayah_count'] = int(rec.get('ayah_count') or 0)
    data['pack'] = pack_id
    data['chunks'] = list(chunks)
    data['chunk_count'] = len(chunks)
    data['bytes'] = int(full_bytes)
    data['file'] = 'unicode_data/packs/%s/chunk-%03d.js' % (pack_id, chunks[0] if chunks else 1)
    return data


def split_pages(header, pages, limit):
    header_bytes = json_bytes(header)
    overhead = 1200
    slices = []
    cur = []
    cur_bytes = 0
    first = True
    for page in pages:
        pb = json_bytes(page) + 2
        reserve = header_bytes if first else 0
        if cur and (cur_bytes + pb + reserve + overhead > limit):
            slices.append(cur)
            cur = []
            cur_bytes = 0
            first = False
        if first and cur_bytes + pb + reserve + overhead > limit and cur:
            slices.append(cur)
            cur = []
            cur_bytes = 0
            first = False
        cur.append(page)
        cur_bytes += pb
    if cur or not slices:
        slices.append(cur)
    return slices


class PackWriter:
    def __init__(self, out_root, pack, limit):
        self.out_root = out_root
        self.pack = pack
        self.limit = limit
        self.chunk_dir = os.path.join(out_root, 'packs', pack['id'])
        os.makedirs(self.chunk_dir, exist_ok=True)
        self.chunks = []
        self.current = None
        self.current_bytes = 0
        self.chunk_bytes = []

    def new_chunk(self):
        if self.current is not None:
            self.flush_current()
        self.current = {'pack': self.pack['id'], 'chunk': len(self.chunks) + 1, 'books': {}, 'parts': []}
        self.current_bytes = 200

    def flush_current(self):
        if self.current is None:
            return
        if not self.current['books'] and not self.current['parts']:
            self.current = None
            self.current_bytes = 0
            return
        chunk_no = self.current['chunk']
        payload = self.current
        text = ('window.__MJB_PACK_CHUNK__=window.__MJB_PACK_CHUNK__||{};\n'
                'window.__MJB_PACK_CHUNK__["%s:%d"]=%s;\n' % (
                    self.pack['id'], chunk_no, compact_json(payload)))
        path = os.path.join(self.chunk_dir, 'chunk-%03d.js' % chunk_no)
        with open(path, 'w', encoding='utf-8', newline='\n') as handle:
            handle.write(text)
        self.chunks.append(chunk_no)
        self.chunk_bytes.append(len(text.encode('utf-8')))
        self.current = None
        self.current_bytes = 0

    def add_book(self, rec):
        book_id = str(rec.get('book_id') or rec.get('id') or '')
        full_bytes = json_bytes(rec)
        overhead = 600
        if full_bytes + overhead <= self.limit:
            if self.current is None:
                self.new_chunk()
            elif self.current_bytes + full_bytes + overhead > self.limit:
                self.flush_current()
                self.new_chunk()
            self.current['books'][book_id] = rec
            self.current_bytes += full_bytes + 2
            return [self.current['chunk']]

        header = OrderedDict((k, v) for k, v in rec.items() if k != 'pages')
        pages = rec.get('pages') or []
        slices = split_pages(header, pages, self.limit)
        part_total = len(slices)
        chunks_used = []
        self.flush_current()
        for part_idx, page_slice in enumerate(slices):
            self.new_chunk()
            if part_idx == 0:
                first_rec = OrderedDict(header)
                first_rec['pages'] = page_slice
                first_rec['_partTotal'] = part_total
                self.current['books'][book_id] = first_rec
            else:
                self.current['parts'].append({
                    'id': book_id,
                    'part': part_idx,
                    'pages': page_slice,
                })
            chunks_used.append(self.current['chunk'])
            self.flush_current()
        return chunks_used


def main():
    parser = argparse.ArgumentParser(description='Build categorized, chunked Unicode Unicode packs')
    parser.add_argument('--source', default=DEFAULT_SOURCE, help='Sibling Maktaba Jibreel project folder')
    parser.add_argument('--out', default=DEFAULT_OUT, help='Output folder (unicode_data)')
    parser.add_argument('--chunk-mb', type=float, default=DEFAULT_CHUNK_MB, help='Target chunk size in MB')
    parser.add_argument('--packs', default='', help='Optional comma-separated pack ids to build (catalog still includes all selected?)')
    args = parser.parse_args()

    started = time.time()
    source_root = os.path.abspath(args.source)
    out_root = os.path.abspath(args.out)
    os.makedirs(os.path.join(out_root, 'packs'), exist_ok=True)
    limit = int(args.chunk_mb * 1024 * 1024)
    only_packs = set(p for p in args.packs.split(',') if p)

    seen_ids = {}
    skipped_dups = []
    books_catalog = []
    packs_catalog = []
    total_chars = 0
    total_pages = 0
    total_headings = 0
    total_raw_bytes = 0

    for pack in PACK_DEFS:
        if only_packs and pack['id'] not in only_packs:
            continue
        writer = PackWriter(out_root, pack, limit)
        book_count = 0
        pack_chars = 0
        pack_pages = 0
        pack_headings = 0
        pack_raw = 0
        pack_langs = {}
        pack_cats = OrderedDict()
        for rec in iter_records(source_root, pack):
            book_id = str(rec.get('book_id') or rec.get('id') or '')
            if not book_id:
                continue
            if book_id in seen_ids:
                skipped_dups.append((book_id, pack['id'], seen_ids[book_id]))
                continue
            seen_ids[book_id] = pack['id']
            for drop_key in ('key', 'id', 'source', 'file_name', 'extracted_at', 'base_dir'):
                rec.pop(drop_key, None)
            pages = rec.get('pages') if isinstance(rec.get('pages'), list) else []
            toc_raw = rec.get('toc') if isinstance(rec.get('toc'), list) else []
            toc = []
            for t in toc_raw:
                if not isinstance(t, dict):
                    continue
                toc.append(OrderedDict([
                    ('heading', t.get('heading') or ''),
                    ('page', t.get('page') if t.get('page') not in (None, '') else 1),
                ]))
            rec['pages'] = pages
            rec['toc'] = toc
            chunks_used = writer.add_book(rec)
            full_bytes = json_bytes(rec)
            total_raw_bytes += full_bytes
            pack_raw += full_bytes
            chars = int(rec.get('text_length') or 0)
            pg = int(rec.get('page_count') or 0)
            hd = int(rec.get('total_headings') or 0)
            total_chars += chars
            total_pages += pg
            total_headings += hd
            pack_chars += chars
            pack_pages += pg
            pack_headings += hd
            lang = rec.get('language') or 'ur'
            pack_langs[lang] = pack_langs.get(lang, 0) + 1
            cat = rec.get('category') or ''
            if cat:
                top = cat.split('/')[0]
                pack_cats[top] = pack_cats.get(top, 0) + 1
            books_catalog.append(build_catalog_book(rec, pack['id'], chunks_used, full_bytes))
            book_count += 1
        writer.flush_current()
        pack_total_bytes = sum(writer.chunk_bytes)
        packs_catalog.append(OrderedDict([
            ('id', pack['id']),
            ('title', pack['title']),
            ('description', pack['description']),
            ('book_count', book_count),
            ('bytes', pack_total_bytes),
            ('chunk_count', len(writer.chunks)),
            ('chunk_bytes', writer.chunk_bytes),
            ('default', bool(pack.get('default'))),
            ('languages', pack_langs),
            ('categories', list(pack_cats.keys())),
            ('stats', OrderedDict([
                ('characters', pack_chars),
                ('pages', pack_pages),
                ('headings', pack_headings),
                ('raw_bytes', pack_raw),
            ])),
        ]))
        print('%-15s books=%4d chunks=%3d size=%7.1f MB' % (
            pack['id'], book_count, len(writer.chunks), pack_total_bytes / (1024 * 1024)), flush=True)

    library = []
    manifest_path = os.path.join(
        source_root, 'books', 'Maktaba Jibreel Data Extract Software', 'manifest.json')
    if os.path.exists(manifest_path):
        with open(manifest_path, 'r', encoding='utf-8') as handle:
            manifest = json.load(handle)
        library = manifest.get('books_manifest') or []

    catalog = OrderedDict([
        ('generated_at', time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())),
        ('source', 'Maktaba Jibreel datasets (sibling project)'),
        ('stats', OrderedDict([
            ('books', len(books_catalog)),
            ('packs', len(packs_catalog)),
            ('default_packs', [p['id'] for p in packs_catalog if p.get('default')]),
            ('page_count', total_pages),
            ('total_headings', total_headings),
            ('total_characters', total_chars),
            ('total_bytes', total_raw_bytes),
            ('library_books', len(library)),
            ('duplicate_books_skipped', len(skipped_dups)),
            ('language_counts', {}),
        ])),
        ('packs', packs_catalog),
        ('books', books_catalog),
    ])
    lang_counts = {}
    for b in books_catalog:
        lang = b.get('language') or 'ur'
        lang_counts[lang] = lang_counts.get(lang, 0) + 1
    catalog['stats']['language_counts'] = lang_counts
    catalog['stats']['default_bytes'] = sum(p['bytes'] for p in packs_catalog if p.get('default'))

    catalog_path = os.path.join(out_root, 'catalog.js')
    with open(catalog_path, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write('window.MJB_UNICODE_CATALOG=')
        handle.write(compact_json(catalog))
        handle.write(';\n')

    library_path = os.path.join(out_root, 'library.js')
    with open(library_path, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write('window.MJB_UNICODE_LIBRARY={"books":')
        handle.write(compact_json(library))
        handle.write('};\n')

    print('---')
    print('Catalog:', catalog_path, '%.2f MB' % (os.path.getsize(catalog_path) / (1024 * 1024)))
    print('Library:', library_path, '%.2f MB' % (os.path.getsize(library_path) / (1024 * 1024)))
    print('Books: %d in %d packs (unique)' % (len(books_catalog), len(packs_catalog)))
    print('Packs total: %.1f MB in %d chunks' % (
        sum(p['bytes'] for p in packs_catalog) / (1024 * 1024),
        sum(p['chunk_count'] for p in packs_catalog)))
    print('Library manifest books:', len(library))
    print('Duplicates skipped:', len(skipped_dups))
    print('Done in %.1fs' % (time.time() - started))


if __name__ == '__main__':
    main()
