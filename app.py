from flask import Flask, render_template
from api.estoque import estoque_bp
from api.faturamento import faturamento_bp
from api.usuario import usuario_bp

app = Flask(__name__, template_folder="template")

@app.route("/", methods=["GET"])
def home():
    return render_template("home.html")

@app.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}, 200

# Blueprints
app.register_blueprint(estoque_bp)
app.register_blueprint(faturamento_bp)

if __name__ == "__main__":
    # Para rodar local sem gunicorn:
    import os
    port = int(os.getenv("PORT", "10000"))
    app.run(host="0.0.0.0", port=port, debug=True)
