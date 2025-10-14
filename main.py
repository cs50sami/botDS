import os
import random
from typing import List

import discord
from discord import Embed, Interaction
from discord.ext import commands
from dotenv import load_dotenv
import asyncio

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# -----------------------
#      Configurações
# -----------------------
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True       
intents.voice_states = True  

bot = commands.Bot(command_prefix="/", intents=intents, help_command=None)


# -----------------------
# Utilitárias
# -----------------------
def embaralhar_vetor_criativo(vetor: List):
    """Embaralhamento Fisher-Yates (in-place)."""
    for i in range(len(vetor) - 1, 0, -1):
        j = random.randint(0, i)
        vetor[i], vetor[j] = vetor[j], vetor[i]
    return vetor


def construir_times(membros: List, num_times: int) -> List[List]:
    """Distribui membros em num_times times, de forma round-robin."""
    times = [[] for _ in range(num_times)]
    for i, membro in enumerate(membros):
        times[i % num_times].append(membro)
    return times


def membros_validos_do_channel(channel):
    """Retorna membros não-bot do canal de voz"""
    return [m for m in channel.members if not m.bot]


def criar_embeds_times(times: List[List]) -> List[Embed]:
    """Gera uma lista de Embeds para cada time."""
    embeds = []
    for idx, time in enumerate(times):
        nomes = "\n".join(m.display_name if hasattr(m, "display_name") else str(m) for m in time) or "—"
        embed = Embed(title=f"Time {idx + 1}", description=nomes, color=discord.Color.blue())
        embed.set_footer(text=f"{len(time)} jogador(es)")
        embeds.append(embed)
    return embeds


# -----------------------
# Evento on_ready
# -----------------------
@bot.event
async def on_ready():
    print(f"✅ Logado como {bot.user} (id: {bot.user.id})")
    # Sincroniza comandos de aplicação (slash)
    await bot.tree.sync()
    print(f"🔁 Comandos sincronizados. Conectado a {len(bot.guilds)} servidores:")
    for g in bot.guilds:
        print(f"  - {g.name}")


# -----------------------
# COMANDOS (slash)
# -----------------------

@bot.tree.command(name="criar_times", description="Cria times de acordo com a quantidade de times desejada (a partir dos membros do seu canal de voz).")
async def criar_times(interaction: Interaction, num_times: int):
    await interaction.response.defer()
    voice_state = interaction.user.voice
    if not voice_state or not voice_state.channel:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="Você não está em um canal de voz!", color=discord.Color.red()))

    members = membros_validos_do_channel(voice_state.channel)
    if num_times <= 0:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="Número de times deve ser maior que zero!", color=discord.Color.red()))

    if len(members) < num_times:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="Não há membros suficientes na call para formar a quantidade desejada de times!", color=discord.Color.red()))

    embaralhar_vetor_criativo(members)
    times = construir_times(members, num_times)
    embeds = criar_embeds_times(times)

    for embed in embeds:
        await interaction.followup.send(embed=embed)


# Presets: criar_times16, criar_times20, criar_times40 (só chamam o fluxo acima com números fixos)
@bot.tree.command(name="criar_times16", description="Cria 4 times com 16 membros (4 por time) — usa os membros do seu VC.")
async def criar_times16(interaction: Interaction):
    await interaction.response.defer()
    voice_state = interaction.user.voice
    if not voice_state or not voice_state.channel:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="Você não está em um canal de voz!", color=discord.Color.red()))

    members = membros_validos_do_channel(voice_state.channel)
    if len(members) < 16:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="É necessário 16 membros na call para esse preset.", color=discord.Color.red()))

    embaralhar_vetor_criativo(members)
    times = construir_times(members[:16], 4)  # usa somente os 16 primeiros embaralhados
    for embed in criar_embeds_times(times):
        await interaction.followup.send(embed=embed)


@bot.tree.command(name="criar_times20", description="Cria 4 times com 20 membros (5 por time) — usa os membros do seu VC.")
async def criar_times20(interaction: Interaction):
    await interaction.response.defer()
    voice_state = interaction.user.voice
    if not voice_state or not voice_state.channel:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="Você não está em um canal de voz!", color=discord.Color.red()))

    members = membros_validos_do_channel(voice_state.channel)
    if len(members) < 20:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="É necessário 20 membros na call para esse preset.", color=discord.Color.red()))

    embaralhar_vetor_criativo(members)
    times = construir_times(members[:20], 4)
    for embed in criar_embeds_times(times):
        await interaction.followup.send(embed=embed)


@bot.tree.command(name="criar_times40", description="Cria 8 times com 40 membros (5 por time) — usa os membros do seu VC.")
async def criar_times40(interaction: Interaction):
    await interaction.response.defer()
    voice_state = interaction.user.voice
    if not voice_state or not voice_state.channel:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="Você não está em um canal de voz!", color=discord.Color.red()))

    members = membros_validos_do_channel(voice_state.channel)
    if len(members) < 40:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="É necessário 40 membros na call para esse preset.", color=discord.Color.red()))

    embaralhar_vetor_criativo(members)
    times = construir_times(members[:40], 8)
    for embed in criar_embeds_times(times):
        await interaction.followup.send(embed=embed)


# Sortear capitães (4)
@bot.tree.command(name="sortear_capitaes", description="Sorteia de forma aleatória 4 capitães entre os membros do seu canal de voz.")
async def sortear_capitaes(interaction: Interaction):
    await interaction.response.defer()
    voice_state = interaction.user.voice
    if not voice_state or not voice_state.channel:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="Você não está em um canal de voz!", color=discord.Color.red()))

    members = membros_validos_do_channel(voice_state.channel)
    if len(members) < 4:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="Número de jogadores na call não é igual ou maior que 4!", color=discord.Color.red()))

    embaralhar_vetor_criativo(members)
    captains = random.sample(members, 4)
    for i, member in enumerate(captains, start=1):
        embed = Embed(title=f"Capitão do Time {i}", description=f"{member.display_name}", color=discord.Color.gold())
        await interaction.followup.send(embed=embed)


# Sortear capitães (8)
@bot.tree.command(name="sortear_capitaes8", description="Sorteia de forma aleatória 8 capitães entre os membros do seu canal de voz.")
async def sortear_capitaes8(interaction: Interaction):
    await interaction.response.defer()
    voice_state = interaction.user.voice
    if not voice_state or not voice_state.channel:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="Você não está em um canal de voz!", color=discord.Color.red()))

    members = membros_validos_do_channel(voice_state.channel)
    if len(members) < 8:
        return await interaction.followup.send(embed=Embed(title="Ops!", description="Número de jogadores na call não é igual ou maior que 8!", color=discord.Color.red()))

    embaralhar_vetor_criativo(members)
    captains = random.sample(members, 8)
    for i, member in enumerate(captains, start=1):
        embed = Embed(title=f"Capitão do Time {i}", description=f"{member.display_name}", color=discord.Color.gold())
        await interaction.followup.send(embed=embed)


@bot.tree.command(
    name="criar_times_por_lista",
    description="Cria times com quantidade personalizada de jogadores."
)
async def times_custom(interaction: Interaction, membros: str, jogadores_por_time: int):
    await interaction.response.defer()

    # Processa nomes
    lista_membros = [m.strip() for m in membros.split(",") if m.strip()]

    # Validações básicas
    if jogadores_por_time <= 0:
        return await interaction.followup.send(embed=Embed(
            title="Ops!",
            description="A quantidade de jogadores por time deve ser maior que zero!",
            color=discord.Color.red()
        ))

    if len(lista_membros) < jogadores_por_time:
        return await interaction.followup.send(embed=Embed(
            title="Ops!",
            description=f"Você precisa de pelo menos {jogadores_por_time} nomes para formar um time!",
            color=discord.Color.red()
        ))

    # Embaralha e divide em times
    embaralhar_vetor_criativo(lista_membros)
    times = [lista_membros[i:i + jogadores_por_time] for i in range(0, len(lista_membros), jogadores_por_time)]

    # Mostra times sendo sorteados
    for i, time in enumerate(times, start=1):
        capitao = random.choice(time)
        time_formatado = [f"{jogador} (capitão)" if jogador == capitao else jogador for jogador in time]

        embed = Embed(title=f"Sorteando Time {i}...", description="Preparando o sorteio...", color=discord.Color.blue())
        msg = await interaction.followup.send(embed=embed, wait=True)

        nomes_revelados = []
        total = len(time_formatado)

        # Revela nome a nome com barra de progresso
        for idx, nome in enumerate(time_formatado, start=1):
            nomes_revelados.append(nome)

            # Calcula progresso e cria barra no estilo HUD
            progresso = int((idx / total) * 10)
            percentual = int((idx / total) * 100)
            barra = f"{'▰' * progresso}{'▱' * (10 - progresso)} {percentual}%"

            # Atualiza visual no embed
            embed.description = (
                f"```\n{barra}\n```"
                f"**Jogadores:**\n" + "\n".join(nomes_revelados)
            )
            await msg.edit(embed=embed)
            await asyncio.sleep(0.5)  # tempo entre nomes

        # Finaliza visual do time
        embed.title = f"Time {i}"
        embed.color = discord.Color.green()
        # embed.set_footer(text=f"{len(time)} jogador(es)")
        embed.description = "\n".join(nomes_revelados)
        await msg.edit(embed=embed)
        await asyncio.sleep(1)



# Help / listar todos os comandos
@bot.tree.command(name="help", description="Exibe a lista de comandos disponíveis.")
async def help_cmd(interaction: Interaction):

    embed = Embed(title="Lista de Comandos", color=discord.Color.blue())
    embed.add_field(name=":small_blue_diamond: /criar_times <num_times>", value="Cria times com os membros da sua call.", inline=False)
    embed.add_field(name=":small_blue_diamond: /criar_times16", value="Cria 4 times usando 16 membros (4 por time).", inline=False)
    embed.add_field(name=":small_blue_diamond: /criar_times20", value="Cria 4 times usando 20 membros (5 por time).", inline=False)
    embed.add_field(name=":small_blue_diamond: /criar_times40", value="Cria 8 times usando 40 membros (5 por time).", inline=False)
    embed.add_field(name=":small_blue_diamond: /sortear_capitaes", value="Sorteia 4 capitães aleatórios.", inline=False)
    embed.add_field(name=":small_blue_diamond:/sortear_capitaes8", value="Sorteia 8 capitães aleatórios.", inline=False)
    embed.add_field(name=":small_blue_diamond: /criar_times_por_lista <nicks>", value="Cria times a partir de nicks separados por vírgula.", inline=False)
    await interaction.response.send_message(embed=embed)


# -----------------------
#        Execução
# -----------------------
if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError(" Token não encontrado.")
    bot.run(TOKEN)
