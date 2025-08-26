# https://www.cnblogs.com/nopdan/p/16317129.html
from collections import defaultdict
from pathlib import Path
import sys
from typing import Optional
from pypinyin import lazy_pinyin
from utils import BytesReader, BytesWriter

the_encoding = 'utf-16-le'

def read_pys(data: bytes) -> tuple[list[str], int]:
  reader = BytesReader(data, 0x1540)
  pyslen = reader.rint32()
  pys = [None] * pyslen
  for _ in range(pyslen):
    idx = reader.rint16()
    pys[idx] = reader.rpstr(the_encoding)
  return (pys, reader.offset)

def wprefabs(title: str, words: list[tuple[list[str], list[str, int]]]) -> bytes:
  data = Path(__file__).parent / "seed.scel"
  data = data.read_bytes()
  pys, _ = read_pys(data)
  out = BytesWriter(bytearray(data[:0x2628]))
  out.wint32(len(words), offset=0x120)
  out.wint32(sum((len(sames) for _, sames in words), 0), offset=0x124)
  out.wbytes(title.encode(the_encoding), offset=0x130)
  rmap = {e: i for i, e in enumerate(pys)}
  for py, sames in words:
    out.wint16(len(sames)).wint16(len(py) << 1)
    for ch in py:
      out.wint16(rmap[ch])
    for (word, idx) in sames:
      out.wpstr(word, the_encoding)
      out.wint16(10).wint16(idx).wbytes(b'\x00' * 8)
  return out.data
def wwords(title: str, words: list[str]):
  dick = defaultdict(list)
  i = 0
  for word in words:
    dick[tuple(lazy_pinyin(word))].append((word, i))
    i += 1
  return wprefabs(title, dick.items())

def work(in_path: Optional[str]):
  if in_path is None:
    title, words = '🐱 测试下', ['倭石住冒'] # 我是猪猫
    out_path = Path("out.scel")
  else:
    path = Path(in_path)
    words = path.read_text().splitlines()
    title, words = words[0], words[1:]
    out_path = path.parent / f"{path.stem}.scel"
  data = wwords(title, words)
  out_path.write_bytes(data)
  print(f"Written to {out_path} .")


if __name__ == '__main__':
  # wprefabs([([('倭石住冒', 1)])])
  work(sys.argv[1] if len(sys.argv) > 1 else None)
