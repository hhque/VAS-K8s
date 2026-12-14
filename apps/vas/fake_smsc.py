"""Minimal fake SMSC (SMPP 3.4 server) for lab testing.

Accepts binds, answers submit_sm with a message ID, answers enquire_link and
unbind, and logs every message it receives. No delivery, no DLRs.
"""
import asyncio
import itertools
import logging
import os
import struct

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("fake-smsc")

PORT = int(os.getenv("SMPP_PORT", "2775"))
SYSTEM_ID = b"FAKESMSC"

BIND_IDS = {0x00000001: "bind_receiver", 0x00000002: "bind_transmitter", 0x00000009: "bind_transceiver"}
SUBMIT_SM, UNBIND, ENQUIRE_LINK = 0x00000004, 0x00000006, 0x00000015
GENERIC_NACK = 0x80000000
ESME_RINVCMDID = 0x00000003

msg_ids = itertools.count(1)
submitted = 0


def pdu(command_id, status, seq, body=b""):
    return struct.pack(">IIII", 16 + len(body), command_id, status, seq) + body


def cstr(data, pos):
    end = data.index(b"\x00", pos)
    return data[pos:end].decode("latin-1"), end + 1


def parse_submit_sm(body):
    pos = cstr(body, 0)[1]                 # service_type
    pos += 2                               # source ton, npi
    src, pos = cstr(body, pos)
    pos += 2                               # dest ton, npi
    dst, pos = cstr(body, pos)
    pos += 3                               # esm_class, protocol_id, priority_flag
    pos = cstr(body, pos)[1]               # schedule_delivery_time
    pos = cstr(body, pos)[1]               # validity_period
    pos += 4                               # registered_delivery, replace, data_coding, default_msg_id
    sm_len = body[pos]
    text = body[pos + 1:pos + 1 + sm_len].decode("latin-1", errors="replace")
    return src, dst, text


async def handle(reader, writer):
    global submitted
    peer = writer.get_extra_info("peername")
    log.info("connection from %s", peer)
    try:
        while True:
            header = await reader.readexactly(16)
            length, cmd, _status, seq = struct.unpack(">IIII", header)
            body = await reader.readexactly(length - 16) if length > 16 else b""

            if cmd in BIND_IDS:
                system_id, _ = cstr(body, 0)
                log.info("%s from system_id=%s", BIND_IDS[cmd], system_id)
                writer.write(pdu(cmd | 0x80000000, 0, seq, SYSTEM_ID + b"\x00"))
            elif cmd == SUBMIT_SM:
                msg_id = f"{next(msg_ids):010d}"
                submitted += 1
                try:
                    src, dst, text = parse_submit_sm(body)
                    log.info("submit_sm #%d id=%s from=%s to=%s text=%r", submitted, msg_id, src, dst, text)
                except (ValueError, IndexError):
                    log.info("submit_sm #%d id=%s (could not parse body)", submitted, msg_id)
                writer.write(pdu(SUBMIT_SM | 0x80000000, 0, seq, msg_id.encode() + b"\x00"))
            elif cmd == ENQUIRE_LINK:
                writer.write(pdu(ENQUIRE_LINK | 0x80000000, 0, seq))
            elif cmd == UNBIND:
                log.info("unbind from %s", peer)
                writer.write(pdu(UNBIND | 0x80000000, 0, seq))
                await writer.drain()
                break
            elif cmd & 0x80000000:
                pass                               # a response from the client; nothing to do
            else:
                writer.write(pdu(GENERIC_NACK, ESME_RINVCMDID, seq))
            await writer.drain()
    except asyncio.IncompleteReadError:
        pass
    finally:
        log.info("connection closed %s", peer)
        writer.close()


async def main():
    server = await asyncio.start_server(handle, "0.0.0.0", PORT)
    log.info("fake SMSC listening on port %d", PORT)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
