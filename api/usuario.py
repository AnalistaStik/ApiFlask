from flask import Blueprint, jsonify
from database.server import create_connection

usuario_bp = Blueprint('usuario', __name__)

@usuario_bp.route('/api/usuario', methods=['GET'])  
def consulta_usuario():
    try:
        connection = create_connection()
        cursor = connection.cursor()
        cursor.execute('''
                    Select 
                        CdUsr          = Usr.CdUsr
                ,		username       = Usr.NmUsr
                From	TbUsr Usr
                join TbPes Pes on Pes.CdPes = Usr.CdPes

                Order By CdUsr Asc

            ''')
        USUARIO = [dict(zip([column[0] for column in cursor.description], row)) for row in cursor.fetchall()]
        connection.close()
        return jsonify(USUARIO)  # Retorna os dados em formato JSON       
    except Exception as e:
        return jsonify({"error": str(e)}), 500
