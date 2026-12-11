from rich.columns import Columns
from rich.panel import Panel

from equipamento.armadura import Armadura
from equipamento import Equipamento
from interface.funcoes import mostrar_mensagem, limpar_tela
from jogador import Jogador
from random import randint,random
from time import sleep
from rich import print
from rich.table import Table
import som
from partida import Partida


class Loja:
    def __init__(self):
        self.estoque: list[Equipamento] = []
        self.slot = 3
        self.preco_slot = 2
        self.turno = 1

    def entrar_loja(self,jog:Jogador):
        while True :
            limpar_tela()
            self.mostrar_loja(jog)
            if not self.compra(jog) :
                break


    def tem_moeda (self,jog:Jogador,valor):
        if jog.moedas < valor :
            print("[red bold]Moedas insuficiente![/]")
            sleep(0.6)
            return False

        jog.moedas -= valor
        return True

    def novo_equip(self):
        chance = random()
        if chance < 0.60 :
            equip = Equipamento.gerarArma(self.turno)
        elif chance < 0.90 :
            equip = Equipamento.gerarAnel(self.turno)
        else :
            equip = Armadura.gerarArmadura(self.turno)
        self.estoque.append(equip)

    def att_loja(self):
        som.attloja.play()
        mostrar_mensagem("❇️LOJA ATUALIZADA!❇️",
                         estilo="#FFF300",titulo="LOJA")
        self.estoque = []
        for c in range (0,self.slot) :
            self.novo_equip()

    def chance_att_loja(self) :
        chance = random()
        if chance < 0.38 :
            self.att_loja()
        return

    def mostrar_loja(self,jog:Jogador):
        tabelaarma = Table(title="[#FFF300] ⚔️ ARMAS⚔️ [/] ")
        tabelaarma.add_column("#") #indice
        tabelaarma.add_column("Nome")
        tabelaarma.add_column("Dano", style="red")
        tabelaarma.add_column("Agilidade", style="blue")
        tabelaarma.add_column("Preço", style="#FFF300")


        tabelaanel = Table(title="[blue]ANEIS[/]")
        tabelaanel.add_column("#")  # indice
        tabelaanel.add_column("Nome")
        tabelaanel.add_column("Dano", style="red")
        tabelaanel.add_column("Agilidade", style="blue")
        tabelaanel.add_column("Preço", style="#FFF300")

        tabelaarmadura = Table(title="ARMADURAS")
        tabelaarmadura.add_column("#")  # indice
        tabelaarmadura.add_column("Nome")
        tabelaarmadura.add_column("Defesa",style="steel_blue")
        tabelaarmadura.add_column("Preço", style="#FFF300")

        if self.estoque :
            for i, e in enumerate (self.estoque) : # e-> equipamento
                if e.tipo =="arma" :
                    tabelaarma.add_row(str(i),
                                       str(e),
                                       str(e.dano),
                                       str(e.agilidade),
                                       str(e.valor), )
                elif e.tipo == "anel" :
                    tabelaanel.add_row(str(i),
                                       str(e),
                                       str(e.dano),
                                       str(e.agilidade),
                                       str(e.valor), )
                elif e.tipo == "armadura" :
                    tabelaarmadura.add_row(str(i),
                                           str(e),
                                           str(e.defesa),
                                           str(e.valor))
            print(Columns([tabelaarma,tabelaanel]))
            print(tabelaarmadura)

        else :
            mostrar_mensagem(mensagem="[red]Nenhum equipamento disponível na loja![/]",
                             titulo="[#FFF300] ▣ LOJA ▣ [/]",pausa=0)
        print("-="*30)
        texto = f"[#FFF300]Suas [bold]moedas ✪ : {jog.moedas}[/][/]"
        texto += "\n[#FFF300][-4] ✪ Vender itens ✪ [/]"
        texto += f"\n[#2ECC71][-3] ✚ Comprar +1 slot[/] [#FFF300]({self.preco_slot} moedas)[/]"
        texto += f"\n[#3498DB][-2]  Atualizar loja[/] [#FFF300](5 moedas)[/]"
        texto += f"\n[red][-1] ↩️ Voltar[/]"
        painel = Panel(texto,title="suas ações :",width=45)
        print(Columns([painel,jog.mostrar_equipados()]))

    def compra(self, jog: Jogador):
        while True :
            try :
                indice = int(input("sua opção : "))
                if indice in (-4,-3,-2,-1) : #comprar slot,att loja ou sair, é válido
                    break #valor válido, pode continuar

                if 0 <= indice < len(self.estoque) :
                    break #valor válido, pode continuar

            except ValueError :
                print("[red]Digite um valor válido[/]")

        if indice == -1 :
            som.menuvoltarsom.play()
            return #sair da loja

        elif indice == -2 :
            if self.tem_moeda(valor=5,jog=jog) : #verifica se o jogador tem dinheiro pra att loja
                self.att_loja()

        elif indice == -3 : #comprar slot na loja
            if self.tem_moeda(jog=jog,valor=self.preco_slot) :
                som.novo_slot.play()
                self.slot += 1
                self.preco_slot += 1
                self.novo_equip()

        elif indice == -4 : #vender itens
            self.vender(jog=jog)
        else :
            if self.tem_moeda(jog=jog,valor=self.estoque[indice].valor) :
                som.compra.play()
                self.estoque[indice].valor = self.estoque[indice].valor // 2 #vai pro inventário pela metáde do seu valor
                if self.estoque[indice].valor <= 0 :
                    self.estoque[indice].valor = 1

                jog.adicionar_item_inventario(self.estoque[indice])
                jog.ganharXp(self.estoque[indice].valor)
                self.estoque.remove(self.estoque[indice])

        return True

    def vender(self,jog:Jogador):
        from partida import Partida
        while True :
            limpar_tela()
            jog.mostrar_inventario()
            if not jog.inventario :
                return
            indice = Partida.validar_opc(lista=jog.inventario,mensagem="Oque deseja vender? >")
            if indice is None :
                return
            item = jog.inventario[indice]
            if jog.arma is item :
                jog.arma = None
            if jog.anel is item :
                jog.anel = None
            if jog.armadura is item :
                jog.armadura = None

            som.moedas.play()
            mostrar_mensagem(f"{item.nome} Foi vendido por {item.valor} moedas\n"
                             f"moedas : {jog.moedas} -> {jog.moedas + item.valor} ",
                             pausa=1, titulo="[#FFF300] ▣ LOJA ▣ [/]", estilo="#FFF300")
            jog.moedas += item.valor

            jog.inventario.remove(item)



