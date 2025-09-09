from flask import Blueprint, jsonify
from database.server import create_connection

faturamento_bp = Blueprint('faturamento', __name__)

@faturamento_bp.route('/api/faturamento', methods=['GET'])  
def consulta_faturamento():
    try:
        connection = create_connection()
        cursor = connection.cursor()
        cursor.execute('''
                    Select 
                        Codigo = COnvert(varchar,Cli.CdCli)
                    ,	Descricao = Cli.NmCli
                    ,	DtEmissao = DtRcdCon
                    ,	Qtde = Sum(Rco.QtRco)
                    ,	Valor = Sum(Distinct Rcd.VrRcd)

                    From TbRcd Rcd
                    left join	TbFfm Ffm on Ffm.CdFfm = Rcd.FolhaDeFormularioID_Nfe
                    left join	TbRco Rco on Rco.CdRcd = Rcd.CdRcd
                    left join	TbVpo Vpo on Vpo.CdVpo = Rco.CdVpo
                    join	TbVpd Vpd on Vpd.CdVpd = Vpo.CdVpd
                    left join	TbCli Cli on Cli.CdCli = Rcd.CdCli
                    Where
                        Rcd.CdUne = 2
                    and (Rcd.DtRcdCon >= '20240101' or IsNull('20240101','')='')
                    and (Rcd.DtRcdCon <= '20241231' or IsNull('20241231','')='')

                    Group by
                        Cli.CdCli,
                        Cli.NmCli,
                        Rcd.DtRcdCon

            ''')
        FATURAMENTO = [dict(zip([column[0] for column in cursor.description], row)) for row in cursor.fetchall()]
        connection.close()
        return jsonify(FATURAMENTO)  # Retorna os dados em formato JSON       
    except Exception as e:
        return jsonify({"error": str(e)}), 500
