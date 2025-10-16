#Júlia Fortunato dos Santos 
import pandas as pd 
import os #importa o sistema operacional
import tkinter as tk 
from tkinter import ttk, messagebox


NOME_ARQUIVO = 'dados_alunos.csv'#armazena o nome do arquivo que vai armazenar os dados
MEDIA_APROVACAO = 7.0
COLUNAS_DADOS = ['Nome', 'Idade', 'Curso', 'Nota 1', 'Nota 2', 'Nota 3'] #lista do que vai aparecer na coluna

class CadastroAlunos:
    
    def __init__(self):
        self.df = self._carregar_dados() #Serve para carregar os dados do arquivo CSV

    def _carregar_dados(self):
        if os.path.exists(NOME_ARQUIVO) and os.path.getsize(NOME_ARQUIVO) > 0:
            try:
                df = pd.read_csv(NOME_ARQUIVO, sep=',')
                for col in ['Nota 1', 'Nota 2', 'Nota 3']:
                    if col in df.columns:
                        df[col] = pd.to_numeric(df[col], errors='coerce')
                return self._calcular_media_final(df)
            except Exception as e:
                print(f"Erro ao carregar CSV: {e}. Criando novo DataFrame.")
                return self._criar_novo_dataframe()
        else:
            return self._criar_novo_dataframe()

    def _criar_novo_dataframe(self):
        df = pd.DataFrame(columns=COLUNAS_DADOS)
        return self._calcular_media_final(df)

    def _calcular_media_final(self, df_origem):
        if df_origem.empty:
            df_origem['Média Final'] = []
            df_origem['Situação'] = []
            return df_origem

        notas_cols = ['Nota 1', 'Nota 2', 'Nota 3']
        if all(col in df_origem.columns for col in notas_cols): #verifica se todas essas notas estão na coluna de criação
            df_origem['Soma Notas'] = df_origem[notas_cols].sum(axis=1)
            df_origem['Média Final'] = (df_origem['Soma Notas'] / 3).round(2)
            df_origem['Situação'] = df_origem['Média Final'].apply(
                lambda x: 'Aprovado' if x >= MEDIA_APROVACAO else 'Reprovado'
            )
        
        return df_origem

    def salvar_dados(self):
        colunas_para_salvar = self.df.columns.drop(['Soma Notas', 'Média Final', 'Situação'], errors='ignore')
        self.df[colunas_para_salvar].to_csv(NOME_ARQUIVO, index=False, encoding='utf-8')
    
    def adicionar_aluno(self, nome, idade, curso, nota1, nota2, nota3):
        novo_registro = pd.DataFrame([{
            'Nome': nome, 'Idade': idade, 'Curso': curso, 
            'Nota 1': nota1, 'Nota 2': nota2, 'Nota 3': nota3
        }])
        self.df = pd.concat([self.df, novo_registro], ignore_index=True)
        self.df = self._calcular_media_final(self.df)
        self.salvar_dados()

    def obter_df_completo(self):
        return self._calcular_media_final(self.df)

    def obter_df_aprovados(self):
        df_completo = self.obter_df_completo()
        if df_completo.empty: return df_completo
        df_filtrado = df_completo[df_completo['Média Final'] >= MEDIA_APROVACAO].copy()
        return df_filtrado
    
    def obter_df_reprovados(self):
        df_completo = self.obter_df_completo()
        if df_completo.empty: return df_completo
        df_filtrado = df_completo[df_completo['Média Final'] < MEDIA_APROVACAO].copy()
        return df_filtrado

    def exportar_relatorio(self):
        df_filtrado = self.obter_df_aprovados()
        if df_filtrado.empty:
            return False, "Nenhum aluno atingiu a média de aprovação para exportar."
        
        NOME_RELATORIO = 'relatorio_aprovados.csv'
        df_filtrado.to_csv(NOME_RELATORIO, index=False, encoding='utf-8')
        return True, NOME_RELATORIO



class AppCadastro:
    def __init__(self, master):
        self.master = master
        master.title("Sistema de Cadastro Escolar (Pandas/Tkinter)")
        master.geometry("1100x700")

        self.cadastro = CadastroAlunos()
        self.current_df = self.cadastro.obter_df_completo()

       
        style = ttk.Style()
        style.theme_use('clam') 
        
        style.configure("Treeview.Heading", font=('Segoe UI', 11, 'bold'), background='#D9EAF7', foreground="#7227A4")
        style.configure("Treeview", font=('Segoe UI', 10), rowheight=28, background='#FFFFFF')
        style.map('Treeview', background=[('selected', "#DEAAE9")]) 
        
        style.configure("Custom.TButton", font=('Segoe UI', 10, 'bold'), foreground='white', background="#CC00FF", borderwidth=0, relief='flat')

        style.configure("TFrame", background=master.cget('bg')) 
     
        self.entries = {}
        self.nomes_campos = ['Nome', 'Idade', 'Curso', 'Nota 1', 'Nota 2', 'Nota 3']
        
        
        self.notebook = ttk.Notebook(master)
        self.notebook.pack(pady=10, padx=10, fill='both', expand=True)

      
        self.frame_cadastro = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(self.frame_cadastro, text=" Novo Aluno ")
        self._cria_frame_cadastro(self.frame_cadastro)

       
        self.frame_tabela = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.frame_tabela, text=" Consulta e Relatório ")
        self._cria_frame_tabela(self.frame_tabela)
        
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_change)

      
        self.label_status = ttk.Label(master, text=f"Média de Aprovação: {MEDIA_APROVACAO:.2f} | Arquivo de dados: {NOME_ARQUIVO}", 
                                      relief=tk.SUNKEN, anchor=tk.W, font=('Arial', 9))
        self.label_status.pack(fill=tk.X, side=tk.BOTTOM, ipady=3)
        
        self.update_tabela()


   

    def _cria_frame_cadastro(self, frame):
        """Cria o formulário de entrada de dados com layout aprimorado."""
        
        
        center_frame = ttk.Frame(frame)
        center_frame.pack(expand=True, anchor='center')
        
        input_frame = ttk.LabelFrame(center_frame, text=" Preencha os Dados do Aluno ", padding="15 15 15 15", relief='groove')
        input_frame.grid(row=0, column=0, padx=50, pady=50, sticky='nsew')
        
      
        input_frame.columnconfigure(1, weight=1) 

        for i, nome in enumerate(self.nomes_campos):
            label = ttk.Label(input_frame, text=f"{nome}:", font=('Segoe UI', 10))
            label.grid(row=i, column=0, padx=10, pady=8, sticky='w')
            
            entry = ttk.Entry(input_frame, width=50, font=('Segoe UI', 10))
            entry.grid(row=i, column=1, padx=10, pady=8, sticky='ew')
            self.entries[nome] = entry
            
            
            
            if 'Nota' in nome:
                entry.config(validate="key", validatecommand=(frame.register(self._validate_float), '%P'))
            elif 'Idade' in nome:
                entry.config(validate="key", validatecommand=(frame.register(self._validate_int), '%P'))

               
            

      
        btn_adicionar = ttk.Button(input_frame, text="CADASTRAR E SALVAR", 
                                   command=self._adicionar_aluno_gui, 
                                   style="Custom.TButton") 
        btn_adicionar.grid(row=len(self.nomes_campos), column=0, columnspan=2, pady=20, sticky='ew')

    def _cria_frame_tabela(self, frame):
        """Cria a tabela Treeview e os botões de filtro/exportação."""
        
        
        button_frame = ttk.LabelFrame(frame, text=" Opções de Visualização ", padding="10 10 10 10")
        button_frame.pack(fill='x', padx=10, pady=(5, 10))
        
        
        filter_radio_frame = ttk.Frame(button_frame)
        filter_radio_frame.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(filter_radio_frame, text="Mostrar: ", font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 15))
        
        self.filter_var = tk.StringVar(value="Todos")
        ttk.Radiobutton(filter_radio_frame, text="Todos os Alunos", variable=self.filter_var, value="Todos", command=self.update_tabela).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(filter_radio_frame, text="Aprovados", variable=self.filter_var, value="Aprovados", command=self.update_tabela).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(filter_radio_frame, text="Reprovados", variable=self.filter_var, value="Reprovados", command=self.update_tabela).pack(side=tk.LEFT, padx=10)
        
     
        btn_exportar = ttk.Button(button_frame, text="EXPORTAR RELATÓRIO APROVADOS EM CSV", 
                                  command=self._exportar_gui, 
                                  style="Custom.TButton")
        btn_exportar.pack(side=tk.RIGHT, padx=5)
        
        
        tree_frame = ttk.Frame(frame, relief=tk.SUNKEN, borderwidth=1)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        scroll_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        
     
        self.tree = ttk.Treeview(tree_frame, yscrollcommand=scroll_y.set, selectmode="browse", style="Treeview")
        self.tree.pack(fill='both', expand=True)
        scroll_y.config(command=self.tree.yview)


    def _validate_float(self, new_value):
        if new_value == "": return True
        try:
            if new_value.count('.') > 1: return False
            float(new_value)
            return True
        except ValueError:
            return False
            
    def _validate_int(self, new_value):
        if new_value == "": return True
        try:
            int(new_value)
            return True
        except ValueError:
            return False

    def _adicionar_aluno_gui(self):
        try:
            dados = {nome: self.entries[nome].get() for nome in self.nomes_campos}
            
            nome = dados['Nome'].strip()
            idade = int(dados['Idade'] or 0)
            curso = dados['Curso'].strip()
            nota1 = float(dados['Nota 1'] or 0.0)
            nota2 = float(dados['Nota 2'] or 0.0)
            nota3 = float(dados['Nota 3'] or 0.0)

            if not nome or not curso or idade <= 0 or not all(0 <= n <= 10 for n in [nota1, nota2, nota3]):
                raise ValueError("Verifique se todos os campos foram preenchidos corretamente (idade > 0 e notas entre 0 e 10).")

            self.cadastro.adicionar_aluno(nome, idade, curso, nota1, nota2, nota3)
            
            messagebox.showinfo("Sucesso no Cadastro", f"Aluno(a) '{nome}' cadastrado(a) e salvo no CSV!")
            
            
            for nome in self.nomes_campos:
                self.entries[nome].delete(0, tk.END)
                if 'Nota' in nome: self.entries[nome].insert(0)
                elif 'Idade' in nome: self.entries[nome].insert(0)
                elif 'Nome' in nome: self.entries[nome].insert(0)
                elif 'Curso' in nome: self.entries[nome].insert(0)

            self.update_tabela()

        except ValueError as e:
            messagebox.showerror("Erro de Validação", str(e))
        except Exception as e:
            messagebox.showerror("Erro Inesperado", f"Ocorreu um erro: {e}")

    def update_tabela(self):
        
        filtro = self.filter_var.get()
        if filtro == "Todos":
            self.current_df = self.cadastro.obter_df_completo()
        elif filtro == "Aprovados":
            self.current_df = self.cadastro.obter_df_aprovados()
        elif filtro == "Reprovados":
            self.current_df = self.cadastro.obter_df_reprovados()

        df = self.current_df
        self.tree.delete(*self.tree.get_children())
        
        if df.empty:
            self.tree["columns"] = []
            self.tree.heading("#0", text=f"Nenhum aluno '{filtro.lower()}' para exibir.", anchor=tk.CENTER)
            return

        colunas_df = df.columns.tolist()
        try: colunas_df.remove('Soma Notas')
        except ValueError: pass

        self.tree["columns"] = colunas_df
        self.tree.heading("#0", text="#", anchor=tk.CENTER) 
        self.tree.column("#0", width=40, stretch=tk.NO)

        for col in colunas_df:
            self.tree.heading(col, text=col, anchor=tk.CENTER)
            width = 100
            if col == 'Nome' or col == 'Curso': width = 180
            if col == 'Situação': width = 110
            if 'Nota' in col or 'Média' in col: width = 90
            
            self.tree.column(col, width=width, anchor=tk.CENTER, stretch=tk.NO)

        for index, row in df.iterrows():
            valores_exibicao = []
            for col in colunas_df:
                v = row[col]
                valores_exibicao.append(
                    f"{v:.2f}" if isinstance(v, (float, pd.Float64Dtype)) else str(v) 
                )
            
            tags = ()
            if 'Situação' in df.columns:
                if row['Situação'] == 'Aprovado':
                    tags = ('aprovado',)
                elif row['Situação'] == 'Reprovado':
                    tags = ('reprovado',)

     
            self.tree.insert("", tk.END, text=str(index+1), values=valores_exibicao, tags=tags)
            
       
        self.tree.tag_configure('aprovado', background='#E7F2E7', foreground='#1D7D2A') 
        self.tree.tag_configure('reprovado', background='#FDEAEA', foreground='#C41E3A')


    def _exportar_gui(self):
        sucesso, mensagem = self.cadastro.exportar_relatorio()
        
        if sucesso:
            messagebox.showinfo("Exportação Concluída", f"Relatório de aprovados exportado com sucesso para o arquivo: {mensagem}")
        else:
            messagebox.showwarning("Exportação", f"⚠️ {mensagem}")

    def _on_tab_change(self, event):
        """Atualiza a tabela ao mudar para a aba de Visualização."""
        selecionado = self.notebook.tab(self.notebook.select(), "text").strip()
        if "Consulta" in selecionado:
            self.update_tabela()


if __name__ == '__main__':
    root = tk.Tk()
    app = AppCadastro(root)
    root.mainloop()