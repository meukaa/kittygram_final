"""Send a build notification without logging credentials or chat details."""
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen


def send():
    token = os.environ['TOKEN'].strip()
    chat = os.environ['CHAT_ID'].strip()
    if not token or not chat:
        sys.exit('Set TELEGRAM_TOKEN and TELEGRAM_TO in repository secrets.')
    if not chat.removeprefix('-').isdecimal():
        sys.exit('TELEGRAM_TO must contain a numeric chat ID.')
    text = ('Kittygram: тесты пройдены, три образа загружены на Docker Hub. '
            + os.environ['GITHUB_SHA'][:7])
    data = urlencode({'chat_id': chat, 'text': text}).encode()
    try:
        with urlopen(f'https://api.telegram.org/bot{token}/sendMessage',
                     data, timeout=20) as response:
            result = json.load(response)
    except HTTPError as error:
        if error.code == 400 and b'chat not found' in error.read().lower():
            sys.exit('Chat not found. Start the bot and check TELEGRAM_TO.')
        if error.code in (401, 404):
            sys.exit('Check TELEGRAM_TOKEN.')
        if error.code == 403:
            sys.exit('Bot cannot send messages to this chat. Check access.')
        sys.exit(f'Telegram returned HTTP {error.code}.')
    except (URLError, ValueError, TimeoutError):
        sys.exit('Could not complete the Telegram request.')
    if not result.get('ok'):
        sys.exit('Telegram rejected the message.')
    print('Telegram accepted the notification.')


if __name__ == '__main__':
    send()
