
import discord
import os
import dotenv
import openai

dotenv.load_dotenv()

TOKEN = os.getenv('DISCORD_SECRET_TOKEN')
openai.api_key = os.getenv('OPENAI_API_KEY')

class MyClient(discord.Client):
    async def on_ready(self):
        print(f'Logged on as {self.user}!')

    async def on_message(self, message):
        print(f'Message from {message.author}: {message.content}')
        if self.user != message.author:
            if self.user in message.mentions:
            # response = openai.OpenAI().responses.create(model="gpt-4.1",
            #                                             input=message.content,
            #                                             reasoning=None,
            #                                             temperature=1,
            #                                             max_output_tokens=2048,
            #                                             top_p=1,
            #                                             store=True)
            # message_to_send = response.output_text
            # await channel.send(message_to_send)
                channel = message.channel
                await channel.send(f"Hello {message.author}How can I help you?")


intents = discord.Intents.default()
intents.message_content = True

client = MyClient(intents=intents)
client.run(TOKEN)








