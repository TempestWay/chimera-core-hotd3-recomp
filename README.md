# The House of the Dead III Recompiled para Chimera

Core experimental da versão arcade Chihiro GDX-0001, baseado em [Kerubu/hotd3-recomp](https://github.com/Kerubu/hotd3-recomp/tree/70029704ea5a8ba6644acdd838bfbf641bda22c9) e nas adaptações de Virtua Cop 3 e Ghost Squad para miniBox.

Não ofereço suporte nem me responsabilizo pelo uso do código.

## Criar um projeto

1. Coloque `hotd3-recomp.chimeraCore` em `cores` no Chimera de 12/12/2026 (414da0c9), Windows x64.
2. Em **New Project**, selecione **The House of the Dead III**. Informe seu `hotd3.zip` e o disco `gdx-0001.chd` nos dois campos. O CHD pode ficar na subpasta `hotd3`.
3. Escolha resolução, proporção, HUD, filtros, mira, região, idioma, dificuldade, vidas, sangue e demais opções antes de criar o projeto.

O padrão é OpenGL, 640 × 480, região Export e Free Play ligado. O core lê o disco diretamente e confere a versão do executável. Use os estados do Chimera para guardar o progresso. As alterações da placa de arcade ficam dentro da sessão.

## Controles locais

| Ação de P1 | Comando |
| --- | --- |
| Mirar | Mouse |
| Atirar | Botão esquerdo |
| Recarregar | Botão direito |
| Start | 1 |
| Ficha | 5 |

Configure os dois eixos e os quatro botões de P2 no Chimera. Atribua uma tecla a **Fast Forward** para usar o multiplicador do projeto. O modo online, o launcher, o atualizador, as músicas externas e os efeitos de alto-falante do controle ficam de fora do core.

## Compilar

O [GitHub Actions](https://github.com/TempestWay/chimera-core-hotd3-recomp/actions/workflows/core.yml) compila o código gerado, o runtime offline e as bibliotecas do miniBox. Baixe o artefato `hotd3-recomp` e extraia o core.

Mantenha este repositório privado. A pasta `generated` contém C++ derivado do executável do jogo. O ZIP, o CHD e o XBE ficam na máquina local. Para regenerar o código, use o commit do Kerubu indicado no início deste documento em ../HOTD3-source, defina HOTD3_XBE com o caminho de work/fs/hod3xb.xbe e execute ./recompile.ps1 no PowerShell com Visual Studio 2022 Build Tools instalado.

## Testes

Coloque cópias dos dois arquivos do jogo em `build/roms` e execute `python standalone/test.py 3650 400`. O teste cria um projeto temporário em `build/standalone`, simula comandos de P1 e salva o último quadro em `play.tga`. Em seguida, `python standalone/states.py 2080` compara oito restaurações de dois estados com os quadros esperados.

Consulte [LICENSE](LICENSE) e [os avisos das dependências](standalone/LICENSES.md).

