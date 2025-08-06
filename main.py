# Libraries
import json
import logging
import discord
from discord.ext import commands
from dotenv import load_dotenv
import os

load_dotenv()
token = os.getenv('DISCORD_TOKEN')

class Client(commands.Bot):
    async def on_ready(self):
        print(f"Logged in as {self.user}")
        try:
            synced = await self.tree.sync()
            print(f"Synced {len(synced)} commands")
        except Exception as e:
            print(f"Error syncing commands: {e}")
            
handler = logging.FileHandler(filename="discord.log",encoding="utf-8",mode="w")
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = Client(command_prefix="sb!",intents=intents)

@client.tree.command(name="fishcalc", description="Calculate time for fishing drops and stuff an hour")
async def fishcalc(interaction: discord.Interaction,fishing_level:int,location:str,fishingtype:str):
    misc = "None"
    event = "None"
    embed = discord.Embed(title="Fishing Calculator",type="rich")
    included_mobs = []
    with open('data/fishing_mobs.json',"r") as fishMobsJSON:
        fishing_mobs = json.load(fishMobsJSON)
    for sea_creature in fishing_mobs:
        if sea_creature["LevelRequirement"]>fishing_level:
            next
        for req in sea_creature["Requirements"]:
            if "Location" in req and req["Location"]!=location:
                next
            elif "Type" in req and req["Type"]!=fishingtype:
                next
            elif "Event" in req and req["Event"]!=event:
                next
            elif "Misc" in req and req["Misc"]!=misc:
                next
            else:
                included_mobs.append(sea_creature)
    drops = {}
    total_weight=0
    for mob in included_mobs:
        total_weight+=mob["Weight"]
    for mob in included_mobs:
        chance = mob["Weight"]/total_weight
        for drop in mob["Drops"]:
            odds = mob["Drops"][drop]
            amount = odds/chance
            if drop in drops:
               drops[drop].append(amount)
            else:
                drops[drop] = [amount]
    listOfDrops = ""
    actualDrops = {}

    for item in drops:
        valueToCheckAgainst = 100000
        amountDropped = 0
        for amount in drops[item]:
            amountDropped += valueToCheckAgainst/amount
        amountNeeded = valueToCheckAgainst/amountDropped
        actualDrops[item] = amountNeeded
    for drop in actualDrops:
        amount = actualDrops[drop]
        listOfDrops = f"{listOfDrops}{drop}: {amount}\n"
    embed.add_field(name="Drops/hr",value=listOfDrops)
    await interaction.response.send_message(embed=embed)


client.run(token=token,log_handler=handler,log_level=logging.DEBUG)