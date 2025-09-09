from flask import Blueprint, jsonify
from database.server import create_connection

estoque_bp = Blueprint('estoque', __name__)

@estoque_bp.route('/api/estoque', methods=['GET'])
def consulta_estoque():
    try:
        connection = create_connection()
        cursor = connection.cursor()

        sql = r"""
        SET NOCOUNT ON;

        ------------------------------------------------------------
        -- Cria tabela temporária
        ------------------------------------------------------------
        CREATE TABLE #Tmp
        (
            Id INT IDENTITY(1,1) PRIMARY KEY,
            CdObj INT NULL,
            CdCcs INT NULL,
            CdLot INT NULL,
            SaldoIni DECIMAL(19,6) NULL
        );
        CREATE INDEX #Idx_TMP ON #Tmp(CdObj, CdCcs, CdLot);

        ------------------------------------------------------------
        -- Insere dados principais
        ------------------------------------------------------------
        INSERT INTO #Tmp (CdObj, CdCcs, CdLot, SaldoIni)
        SELECT
            Let.CdObj,
            Let.CdCcs,
            CdLot = CONVERT(INT, Let.CdLot),
            SaldoIni = SUM(QtLet * (TpLetSin - 2)) - (ISNULL(SldPedido.QtSaldo,0) - ISNULL(ResPed.QtRes,0))
        FROM TbLet Let WITH (NOLOCK)
        JOIN TbObj Obj       ON Obj.CdObj = Let.CdObj
        JOIN TbArvObj ArvObj ON ArvObj.CdObj = 1 AND ArvObj.CdObjFil = Let.CdObj
        LEFT JOIN TbCcs Ccs  ON Ccs.CdCcs = Let.CdCcs
        LEFT JOIN (
            SELECT
                Vpo.CdObj,
                QtSaldo = SUM(ISNULL(Vpo.QtVpo,0) - ISNULL(FatDoc.Qt,0) + ISNULL(Vpo.QtVpoFatCan,0))
            FROM TbVpo Vpo (NOLOCK)
            JOIN TbVpd Vpd (NOLOCK) ON Vpd.CdVpd = Vpo.CdVpd
            JOIN TbUne Une (NOLOCK) ON Une.CdUne = Vpd.CdUne
            JOIN TbObj Obj (NOLOCK) ON Obj.CdObj = Vpo.CdObj
            LEFT JOIN (
                SELECT
                    Rco.CdVpo,
                    Qt = SUM(ISNULL(Rco.QtRcoExp,0))
                FROM TbRco Rco
                LEFT JOIN TbVpo Vpo ON Vpo.CdVpo = Rco.CdVpo
                AND Rco.TpRcoSta <> 3
                AND Rco.CdFin = 28
                GROUP BY Rco.CdVpo
            ) FatDoc ON FatDoc.CdVpo = Vpo.CdVpo
            WHERE (Obj.NmObj LIKE '% %' OR '% %' = '')
              AND Vpo.CdFin IN (2,28)
              AND Vpd.CdTop <> 453
              AND Vpd.TpVpdSta = 1
              AND Vpd.FlVpdAutFat = 1
              AND Vpd.CdCli NOT IN (3626,865)
              AND Vpo.TpVpoSta = 1
            GROUP BY Vpo.CdObj
        ) SldPedido ON SldPedido.CdObj = Let.CdObj
        LEFT JOIN (
            SELECT
                Vpo.CdObj,
                QtRes = SUM(PedRes.Qt + ISNULL(QtVpoFatCan,0) - ISNULL(FatDoc.Qt,0))
            FROM TbVpo Vpo (NOLOCK)
            JOIN TbVpd Vpd (NOLOCK) ON Vpd.CdVpd = Vpo.CdVpd
            JOIN TbCli Cli (NOLOCK) ON Cli.CdCli = Vpd.CdCli
            JOIN TbObj Obj (NOLOCK) ON Obj.CdObj = Vpo.CdObj
            LEFT JOIN (
                SELECT
                    Res.CdVpo,
                    Res.CdObj,
                    Qt = SUM(ISNULL(Res.QtReserva,Met.QtMet)) - ISNULL(EntRet.Qt,0)
                FROM Stik_Pedido_Reserva Res
                JOIN TbMet Met ON Met.CdMet = Res.CdMet
                LEFT JOIN (
                    SELECT
                        Res.CdVpo,
                        Res.CdObj,
                        Qt = SUM(ISNULL(Res.QtReserva,Met.QtMet))
                    FROM Stik_Pedido_Reserva Res
                    LEFT JOIN TbMet Met ON Met.CdMet = Res.CdMet
                    WHERE Res.TpResSin = 3
                    GROUP BY Res.CdVpo, Res.CdObj
                ) EntRet ON EntRet.CdObj = Res.CdObj AND EntRet.CdVpo = Res.CdVpo
                WHERE Res.TpResSin = 1
                GROUP BY Res.CdVpo, Res.CdObj, EntRet.Qt
            ) PedRes ON PedRes.CdVpo = Vpo.CdVpo AND PedRes.CdObj = Vpo.CdObj
            LEFT JOIN (
                SELECT
                    Rco.CdVpo,
                    Qt = SUM(ISNULL(Rco.QtRcoExp,0))
                FROM TbRco Rco
                LEFT JOIN TbVpo Vpo ON Vpo.CdVpo = Rco.CdVpo
                AND Rco.TpRcoSta <> 3
                AND Rco.CdFin = 28
                GROUP BY Rco.CdVpo
            ) FatDoc ON FatDoc.CdVpo = Vpo.CdVpo
            WHERE (Obj.NmObj LIKE '% %' OR '% %' = '')
              AND Vpo.CdFin IN (2,28)
              AND Vpd.CdTop <> 453
              AND Vpd.TpVpdSta = 1
              AND Vpd.FlVpdAutFat = 1
              AND Vpo.TpVpoSta = 1
            GROUP BY Vpo.CdObj
        ) ResPed ON ResPed.CdObj = Let.CdObj
        WHERE Let.CdCcs = 13
          AND (Obj.NmObj LIKE '% %' OR '% %' = '')
          AND Let.CdLotAtv = 2026
          AND Obj.CdObj002 NOT IN (70192,4787)
          AND Obj.CdObj001 = 1
          AND Let.DtLet <= GETDATE()
        GROUP BY Let.CdObj, Let.CdLot, Ccs.NmCcs, Let.CdCcs, SldPedido.QtSaldo, ResPed.QtRes
        HAVING SUM(QtLet * (TpLetSin - 2)) - (ISNULL(SldPedido.QtSaldo,0) - ISNULL(ResPed.QtRes,0)) > 0;

        ------------------------------------------------------------
        -- Insere pais que não estavam na #Tmp
        ------------------------------------------------------------
        INSERT INTO #Tmp (CdObj, CdCcs, CdLot, SaldoIni)
        SELECT DISTINCT Obj.CdObj, 0, NULL, 0
        FROM #Tmp Tmp
        JOIN TbArvObj ArvObj ON ArvObj.CdObjFil = Tmp.CdObj
        JOIN TbObj Obj ON Obj.CdObj = ArvObj.CdObj
        AND Obj.CdObj NOT IN (SELECT CdObj FROM #Tmp);

        ------------------------------------------------------------
        -- Resultado final (ÚLTIMO SELECT)
        ------------------------------------------------------------
        SELECT DISTINCT
            CdObj = Tmp.CdObj,
            NmObj = CASE WHEN Obj.NrObjNiv = 5 AND Obj.CdObj002 = 10180
                         THEN Obj.NmObj + '-' + Lot.NmLot ELSE Obj.NmObj END,
            Lot.CdLot,
            Lot.NmLot,
            Qt = ISNULL((
                SELECT SUM(ISNULL(SaldoIni,0))
                FROM #Tmp
                WHERE CdObj = Tmp.CdObj
                  AND CdLot = Tmp.CdLot
                  AND CdCcs = Tmp.CdCcs
            ),0),
            SetorID = Obj.CdObjLin
        FROM #Tmp Tmp
        JOIN TbObj Obj   ON Obj.CdObj = Tmp.CdObj
        JOIN VwObj Obj1  ON Obj1.CdObj = Obj.CdObj
        LEFT JOIN TbLot Lot ON Lot.CdLot = Tmp.CdLot
        WHERE (Tmp.CdObj = 0 OR 0 = 0)
          AND (Obj.CdObjLin = 0 OR 0 = 0)
          AND (Obj.CdObjMae = 0 OR 0 = 0)
        
        """

        cursor.execute(sql)

        # garantir que estamos no SELECT final
        while cursor.description is None:
            if not cursor.nextset():
                break
        rows = cursor.fetchall()

        colnames = [c[0] for c in cursor.description]
        data = [dict(zip(colnames, r)) for r in rows]

        cursor.close()
        connection.close()

        return jsonify(data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500
