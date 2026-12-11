from random import choices,uniform,randint
from typing import TYPE_CHECKING

import interface.funcoes

from rich import print
from rich.panel import Panel

import som
from equipamento import Equipamento
if TYPE_CHECKING:
    from jogador import Jogador

class Missao :
    def __init__(self,nome,tipo,objetivo,descricao,moedas,xp,equipamento=None):
        self.nome = nome
        self.tipo = tipo
        self.objetivo = objetivo
        self.descricao = descricao
        self.progresso = 0
        self.concluido:bool = False
        self.moedas = moedas
        self.xp = xp
        self.equipamento = equipamento

    def __str__(self):
        return f"{self.nome} ({self.progresso}/{self.objetivo})"

    def verificar(self,jog:"Jogador",dano=0,d20max=None):
        if jog.missao :
            if self.concluido :
                return
            match self.tipo :
                case "dano" :
                    self.progresso += dano #missão acumulativa
                case "d20max" :
                    self.progresso = d20max

            if self.progresso >= self.objetivo :
                self.concluido = True

    def recompensa(self,jog:"Jogador"):
        if self.concluido :
            texto = f"{jog.nome} [#FFF300 bold]ganhou {self.moedas} moedas![/]"
            texto += f"\n[blue]+{self.xp} XP[/]"
            if self.equipamento :
                texto += f"\n{self.equipamento}"
            som.missao_concluida.play()

            interface.funcoes.mostrar_mensagem(texto, estilo="#2ECC71",
                             pausa=1.7, titulo="MISSÃO CONCLUÍDA")
            jog.moedas += self.moedas
            jog.ganharXp(self.xp)
            if self.equipamento :
                jog.adicionar_item_inventario(self.equipamento)
            jog.missao = None #tira a missão do jogador

    @classmethod
    def chance_gerar(cls,jog:"Jogador",turno,rodada):
        if jog.missao : # se o jogador tiver missão vai sair do método
            return
        if jog.roletar_sorte(30) : # 30% ou mais dependendo da sorte do jogador
            jog.missao = Missao.gerar_missao(jog,turno,rodada)
        else :
            return

    @classmethod
    def gerar_missao(cls,jog:"Jogador",turno,rodada):

        chance = {
            "dano":30,
            "d20max":15
        }

        qualidade = {
            "dano": 0.4,
            "d20max":0.6
        }

        missao = choices(list(chance.keys()), #pega o nome do tipo de missão
                         list(chance.values()), #chance de vim cada missão
                         k=1)[0] #pega apenas uma

        dificuldade = uniform(0.1,0.8) #dificuldade da missão, podendo ser até 80% mais difícil

        descricao = str
        nome = str
        objetivo = int

        match missao :
            case "dano" :
                objetivo = randint(5 , int(
                    10 + dificuldade * rodada + turno * 0.05
                ))
                nome = "Mestre da dor ⚔️"
                descricao = f"Acumule [bold red on black]{objetivo} de dano[/] para completar seu objetivo\n"

            case "d20max" :
                d20max = int(min(12 + dificuldade*10, 20)) #limitando o d20max até 20, se dificuldade for 8 = 12+8
                objetivo = randint(8,d20max)
                nome = "Rei do dado de agilidade"
                descricao = f"Tire [bold blue on black]{objetivo} no dado de agilidade[/] para completar seu objetivo\n"

        moedaxmax = int(max (6, turno* qualidade[missao] *0.65 +
                            rodada* 0.7*dificuldade*3.5 +
                            qualidade[missao]*2.2 ) + jog.bonusMoedas)
        moedamin = int(3 + 1.5 * dificuldade * rodada)
        moeda = randint(moedamin,moedaxmax)
        xp = int( 25 +
                  turno * 0.2 +
                  rodada * 2.5 +
                  dificuldade * 5.2 * rodada +
                  qualidade[missao] * 9.5
                  )
        descricao += f"Recompensa:\n[bold #FFF300 on black]{moeda} moedas[/]\n[bold blue on black]{xp} XP[/]"
        equip: Equipamento | None = None
        if jog.roletar_sorte(30) :
            equip = Equipamento.gerarEquipamentoAleatorio(turno,jog)
            descricao += f"\n{equip}"
        return cls(
            nome=nome,
            tipo=missao,
            objetivo=objetivo,
            xp=xp,
            moedas=moeda,
            descricao=descricao,
            equipamento=equip
        )





