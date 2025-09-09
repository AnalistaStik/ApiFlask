import pyodbc

def create_connection():
    server = '45.235.240.135'
    database = 'Stik'
    username = 'ti'
    password = 'Stik0123'
    
    # Criar a string de conexão
    connection_string = f'DRIVER={{SQL Server}};SERVER={server};DATABASE={database};UID={username};PWD={password}'
    
    # Estabelecer a conexão com o banco de dados
    try:
        conn = pyodbc.connect(connection_string)
        return conn
    except pyodbc.Error as e:
        print(f'Erro ao conectar ao banco de dados: {str(e)}')
        return None
    

