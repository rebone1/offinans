from telethon import TelegramClient, events
import datetime
import asyncio
import os
import platform
import subprocess

# python "C:\Users\Lenovo\Desktop\test\Python\goruntuyakalayici.py" 

# Telegram API bilgileri
api_id = 25840424
api_hash = '40402c70e16159b6573a99f9f29ff396'
phone_number = '+905050197665'

# İzlenecek grup ID'leri
izlenecek_grup_idleri = [-807366526]

# Kaydedilecek hedef (Saved Messages ya da kanal/grup/user ID)
hedef_kullanici_id = 1061961913

client = TelegramClient('goruntu_bot_tam', api_id, api_hash)


def gorseli_ac(dosya_adi):
    try:
        sistem = platform.system()
        if sistem == "Windows":
            os.startfile(dosya_adi)
        elif sistem == "Darwin":
            subprocess.run(["open", dosya_adi])
        else:
            subprocess.run(["xdg-open", dosya_adi])
    except Exception as e:
        print(f"Görsel açılırken hata: {e}")


async def main():
    await client.connect()
    if not await client.is_user_authorized():
        await client.send_code_request(phone_number)
        await client.sign_in(phone_number, input('Enter the code: '))

    @client.on(events.NewMessage(chats=izlenecek_grup_idleri))
    async def mesaj_yakalayici(event):
        try:
            zaman = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            grup_adi = event.chat.title if event.chat else str(event.chat_id)
            mesaj = event.message.message or "<boş mesaj>"

            print(f"\n[Tarih: {zaman}] [Grup: {grup_adi}]\nMesaj: {mesaj}")

            if event.photo:
                dosya_adi = f"goruntu_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                await client.download_media(event.media, dosya_adi)
                print(f"Görsel indirildi: {dosya_adi}")

                gorseli_ac(dosya_adi)

                # Gönderilecek açıklama
                aciklama = (
                    f"📅 Tarih: {zaman}\n"
                    f"👥 Grup: {grup_adi}\n"
                    f"💬 Mesaj: {mesaj}"
                )

                await client.send_file(hedef_kullanici_id, dosya_adi, caption=aciklama)

        except Exception as e:
            print(f"Hata oluştu: {e}")

    print("Bot çalışıyor. Görseller indiriliyor, açılıyor ve detaylarıyla birlikte kaydediliyor...")
    await client.run_until_disconnected()


if __name__ == '__main__':
    asyncio.run(main())
