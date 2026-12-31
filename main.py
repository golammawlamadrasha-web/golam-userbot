import os, re, threading; from http.server import BaseHTTPRequestHandler, HTTPServer
from telethon import TelegramClient, events
from telethon.sessions import StringSession

API_ID = int(os.environ['API_ID'])
API_HASH = os.environ['API_HASH']
_m = re.findall(r'1[A-Za-z0-9_-]{100,}={0,2}',''.join( os.environ.get('SESSION', '').split())); SESSION = _m[-1] if _m else ''
print('SESSION len',len(SESSION));SESSION=SESSION+'='*(-(len(SESSION)-1)%4)
p='/etc/secrets/session.txt';SESSION=open(p).read().strip() if os.path.exists(p) else SESSION;print('SESSION len2',len(SESSION))
TARGET = os.environ.get('TARGET_CHAT', 'me')
client = TelegramClient(StringSession(SESSION), API_ID, API_HASH)

def parse_link(link):
    m = re.search(r't\.me/c/(\d+)/(\d+)', link)
    if m:
        return int('-100' + m.group(1)), int(m.group(2))
    m = re.search(r't\.me/([A-Za-z0-9_]+)/(\d+)', link)
    if m:
        return m.group(1), int(m.group(2))
    return None, None

async def get_msg(event, arg):
    if arg and 't.me/' in arg:
        chat, mid = parse_link(arg.strip().split()[0])
        return await client.get_messages(chat, ids=mid)
    if event.is_reply:
        return await event.get_reply_message()
    return None

async def clone_to(msg, target):
    if msg.media:
        path = await client.download_media(msg)
        await client.send_file(target, path, caption=msg.text or '')
        os.remove(path)
    else:
        await client.send_message(target, msg.text or '')

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.ping$'))
async def ping(event):
    await event.edit('✅ Userbot চালু আছে')

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.dl(?:\s+(.+))?$'))
async def dl(event):
    msg = await get_msg(event, event.pattern_match.group(1))
    if not msg or not msg.media:
        return await event.edit('ব্যবহার: private post link দাও বা file message-এ reply করে .dl লেখো')
    await event.edit('⏳ Download হচ্ছে...')
    path = await client.download_media(msg, file='downloads/')
    await event.edit(f'✅ Download হয়েছে: {path}')

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.clone(?:\s+(\S+))?$'))
async def clone(event):
    target = event.pattern_match.group(1) or TARGET
    msg = await get_msg(event, None)
    if not msg:
        return await event.edit('ব্যবহার: post-এ reply করে .clone @yourchannel')
    await event.edit('⏳ Clone হচ্ছে...')
    await clone_to(msg, target)
    await event.edit(f'✅ Clone হয়েছে: {target}')

@client.on(events.NewMessage(outgoing=True, pattern=r'^\.clonepost\s+(\S+)(?:\s+(\S+))?$'))
async def clonepost(event):
    link, target = event.pattern_match.group(1), event.pattern_match.group(2) or TARGET
    msg = await get_msg(event, link)
    if not msg:
        return await event.edit('Post পাওয়া যায়নি — link/account access check করো')
    await event.edit('⏳ Clone হচ্ছে...')
    await clone_to(msg, target)
    await event.edit(f'✅ Clone হয়েছে: {target}')

if __name__ == '__main__':
    os.makedirs('downloads', exist_ok=True)
    H=type('H',(BaseHTTPRequestHandler,),{'do_GET':lambda s:(s.send_response(200),s.end_headers(),s.wfile.write(b'ok')),'log_message':lambda *a:None}); threading.Thread(target=lambda:HTTPServer(('0.0.0.0',int(os.environ.get('PORT',10000))),H).serve_forever(),daemon=True).start(); client.start()
    import asyncio; asyncio.get_event_loop().run_until_complete(client.start()); print('Userbot running. Commands: .ping .dl .clone .clonepost')
    client.run_until_disconnected()
