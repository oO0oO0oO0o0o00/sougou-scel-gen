from typing import Optional

class BytesReader:
  data: bytes
  offset: int
  def __init__(self, data: bytes, offset: int = 0):
    self.data = data
    self.offset = offset
  def rint32(self, le = True, signed = False) -> int:
    return self._rint(4, le, signed)
  def rint16(self, le = True, signed = False) -> int:
    return self._rint(2, le, signed)
  def rpstr(self, encoding: str, lenlen: int = 2) -> str:
    return self.rwlen(lenlen).decode(encoding)
  def rwlen(self, lenlen: int = 2) -> bytes:
    length = self._rint(lenlen, le=True, signed=False)
    return self.rbytes(length)
  def _rint(self, length: int, le: bool, signed: bool) -> int:
    return int.from_bytes(self.rbytes(length), 'little' if le else 'big', signed=signed)
  def rbyte(self) -> int:
    return self.rbytes(1)[0]
  def rbytes(self, length: int) -> bytes:
    new_offset = self.offset + length
    val = self.data[self.offset : new_offset]
    self.offset = new_offset
    return val

class BytesWriter:
  data: bytearray
  def __init__(self, data: Optional[bytes] = None):
    self.data = data or b''
  def wint32(self, value: int, le = True, signed = False, offset: Optional[int] = None) -> 'BytesWriter':
    return self._wint(value, 4, le, signed, offset)
  def wint16(self, value: int, le = True, signed = False, offset: Optional[int] = None) -> 'BytesWriter':
    return self._wint(value, 2, le, signed, offset)
  def wpstr(self, value: str, encoding: str, lenlen: int = 2, offset: Optional[int] = None) -> 'BytesWriter':
    return self.wwlen(value.encode(encoding), lenlen, offset)
  def wwlen(self, value: bytes, lenlen: int = 2, offset: Optional[int] = None) -> 'BytesWriter':
    self._wint(len(value), lenlen, le=True, signed=False, offset=offset)
    return self.wbytes(value, offset = None if offset is None else offset + lenlen)
  def _wint(self, value: int, length: int, le: bool, signed: bool, offset: Optional[int] = None) -> 'BytesWriter':
    return self.wbytes(value.to_bytes(length, 'little' if le else 'big', signed=signed), offset)
  def rbyte(self, val: int, offset: Optional[int] = None) -> 'BytesWriter':
    return self.data.append(val, offset)
  def wbytes(self, data: bytes, offset: Optional[int] = None) -> 'BytesWriter':
    if offset is None:
      self.data.extend(data)
    else:
      self.data[offset : offset + len(data)] = data
    return self
