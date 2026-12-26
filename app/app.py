"""Servidor Flask do sistema de gestão escolar."""
import os
from datetime import date

from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request, url_for, flash
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.database import get_db

load_dotenv()

app = Flask(__name__)
# Fallback apenas para desenvolvimento local — em produção defina SECRET_KEY
app.secret_key = os.environ.get("SECRET_KEY") or "dev-secret-change-me"

STATUS_MATRICULA = ("Matriculada", "Trancada", "Cancelada", "Concluida")


def status_media(media):
    if media is None:
        return "Sem notas"
    if media >= 7.0:
        return "Aprovado"
    if media >= 5.0:
        return "Recuperação"
    return "Reprovado"


@app.get("/health")
def health():
    try:
        with get_db() as db:
            db.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Exception as exc:  # noqa: BLE001
        return jsonify({"status": "error", "detail": str(exc)}), 503


@app.get("/")
def dashboard():
    with get_db() as db:
        totais = db.execute(text("""
            SELECT
                (SELECT COUNT(*) FROM alunos)     AS alunos,
                (SELECT COUNT(*) FROM turmas)     AS turmas,
                (SELECT COUNT(*) FROM matriculas) AS matriculas
        """)).mappings().one()
        por_status = db.execute(text("""
            SELECT status, COUNT(*) AS total FROM matriculas GROUP BY status
        """)).mappings().all()
        ultimas = db.execute(text("""
            SELECT m.id_matricula, a.id_aluno, a.nome_aluno, c.nome_curso, t.ano, m.status
            FROM matriculas m
            JOIN alunos a   ON a.id_aluno = m.id_aluno
            JOIN turmas t   ON t.id_turma = m.id_turma
            JOIN cursos c   ON c.id_curso = t.id_curso
            ORDER BY m.id_matricula DESC
            LIMIT 5
        """)).mappings().all()
    return render_template("index.html", totais=totais,
                           por_status=por_status, ultimas=ultimas)


# ---------------------------------------------------------------------------
# Alunos
# ---------------------------------------------------------------------------

@app.get("/alunos")
def alunos():
    q = request.args.get("q", "").strip()
    params = {"q": f"%{q}%"}
    sql = """
        SELECT id_aluno, nome_aluno, email, cpf, data_nascimento
        FROM alunos
    """
    if q:
        sql += " WHERE nome_aluno LIKE :q OR CAST(id_aluno AS CHAR) = :id_exato"
        params["id_exato"] = q
    sql += " ORDER BY nome_aluno"
    with get_db() as db:
        lista = db.execute(text(sql), params).mappings().all()
    return render_template("alunos.html", alunos=lista, q=q)


@app.post("/alunos")
def criar_aluno():
    form = request.form
    try:
        with get_db() as db:
            db.execute(text("""
                INSERT INTO alunos
                    (nome_aluno, nome_pai, nome_mae, email, cpf, senha,
                     data_nascimento, rua, numero_da_casa, bairro, cidade,
                     estado, cep, telefone_aluno)
                VALUES
                    (:nome_aluno, :nome_pai, :nome_mae, :email, :cpf, :senha,
                     :data_nascimento, :rua, :numero_da_casa, :bairro, :cidade,
                     :estado, :cep, :telefone_aluno)
            """), {
                "nome_aluno": form.get("nome_aluno", "").strip(),
                "nome_pai": form.get("nome_pai", "").strip() or None,
                "nome_mae": form.get("nome_mae", "").strip() or None,
                "email": form.get("email", "").strip(),
                "cpf": form.get("cpf", "").strip(),
                "senha": form.get("senha", "").strip(),
                "data_nascimento": form.get("data_nascimento") or None,
                "rua": form.get("rua", "").strip() or None,
                "numero_da_casa": form.get("numero_da_casa", "").strip() or None,
                "bairro": form.get("bairro", "").strip() or None,
                "cidade": form.get("cidade", "").strip() or None,
                "estado": form.get("estado", "").strip() or None,
                "cep": form.get("cep", "").strip() or None,
                "telefone_aluno": form.get("telefone_aluno", "").strip() or None,
            })
        flash("Aluno cadastrado com sucesso!", "success")
    except IntegrityError:
        flash("E-mail ou CPF já cadastrado para outro aluno.", "danger")
    except Exception as exc:  # noqa: BLE001
        flash(f"Erro ao cadastrar aluno: {exc}", "danger")
    return redirect(url_for("alunos", q=request.form.get("q", "")))


# ---------------------------------------------------------------------------
# Turmas
# ---------------------------------------------------------------------------

@app.get("/turmas")
def turmas():
    with get_db() as db:
        lista = db.execute(text("""
            SELECT t.id_turma, c.nome_curso, t.turno, t.ano, t.semestre,
                   t.vagas, s.nome AS sala,
                   f.nome_funcionario AS professor,
                   COUNT(m.id_matricula) AS matriculados
            FROM turmas t
            JOIN cursos c      ON c.id_curso = t.id_curso
            JOIN salas s       ON s.id_sala = t.id_sala
            JOIN funcionarios f ON f.id_funcionario = t.professor_titular_id
            LEFT JOIN matriculas m ON m.id_turma = t.id_turma
                                   AND m.status = 'Matriculada'
            GROUP BY t.id_turma, c.nome_curso, t.turno, t.ano, t.semestre,
                     t.vagas, s.nome, f.nome_funcionario
            ORDER BY t.ano DESC, t.semestre DESC, c.nome_curso
        """)).mappings().all()
    return render_template("turmas.html", turmas=lista)


@app.get("/turmas/<int:turma_id>")
def turma_detalhe(turma_id):
    with get_db() as db:
        turma = db.execute(text("""
            SELECT t.id_turma, c.nome_curso, t.turno, t.ano, t.semestre,
                   t.vagas, s.nome AS sala, f.nome_funcionario AS professor
            FROM turmas t
            JOIN cursos c       ON c.id_curso = t.id_curso
            JOIN salas s        ON s.id_sala = t.id_sala
            JOIN funcionarios f ON f.id_funcionario = t.professor_titular_id
            WHERE t.id_turma = :id
        """), {"id": turma_id}).mappings().first()
        if turma is None:
            flash("Turma não encontrada.", "warning")
            return redirect(url_for("turmas"))
        matriculados = db.execute(text("""
            SELECT m.id_matricula, a.id_aluno, a.nome_aluno, m.status,
                   m.data_matricula
            FROM matriculas m
            JOIN alunos a ON a.id_aluno = m.id_aluno
            WHERE m.id_turma = :id
            ORDER BY a.nome_aluno
        """), {"id": turma_id}).mappings().all()
        disponiveis = db.execute(text("""
            SELECT a.id_aluno, a.nome_aluno
            FROM alunos a
            WHERE a.id_aluno NOT IN (
                SELECT id_aluno FROM matriculas WHERE id_turma = :id
            )
            ORDER BY a.nome_aluno
        """), {"id": turma_id}).mappings().all()
    return render_template("turma_detalhe.html", turma=turma,
                           matriculados=matriculados, disponiveis=disponiveis,
                           status_opcoes=STATUS_MATRICULA)


@app.post("/turmas/<int:turma_id>/matriculas")
def criar_matricula(turma_id):
    form = request.form
    try:
        with get_db() as db:
            db.execute(text("""
                INSERT INTO matriculas (id_aluno, id_turma, data_matricula, status)
                VALUES (:id_aluno, :id_turma, :data, :status)
            """), {
                "id_aluno": form.get("id_aluno"),
                "id_turma": turma_id,
                "data": form.get("data_matricula") or date.today(),
                "status": form.get("status", "Matriculada"),
            })
        flash("Matrícula realizada com sucesso!", "success")
    except IntegrityError:
        flash("Este aluno já possui matrícula nesta turma.", "danger")
    except Exception as exc:  # noqa: BLE001
        flash(f"Erro ao matricular: {exc}", "danger")
    return redirect(url_for("turma_detalhe", turma_id=turma_id))


# ---------------------------------------------------------------------------
# Boletim
# ---------------------------------------------------------------------------

@app.get("/boletim")
def boletim():
    """Lista alunos para escolher de quem consultar o boletim."""
    with get_db() as db:
        lista = db.execute(text("""
            SELECT DISTINCT a.id_aluno, a.nome_aluno
            FROM alunos a
            JOIN matriculas m ON m.id_aluno = a.id_aluno
            ORDER BY a.nome_aluno
        """)).mappings().all()
    return render_template("boletim.html", alunos=lista)


@app.get("/alunos/<int:aluno_id>/boletim")
def boletim_aluno(aluno_id):
    with get_db() as db:
        aluno = db.execute(text("""
            SELECT id_aluno, nome_aluno FROM alunos WHERE id_aluno = :id
        """), {"id": aluno_id}).mappings().first()
        if aluno is None:
            flash("Aluno não encontrado.", "warning")
            return redirect(url_for("boletim"))
        matriculas = [dict(m) for m in db.execute(text("""
            SELECT m.id_matricula, c.nome_curso, t.ano, t.semestre, t.turno,
                   m.status,
                   (SELECT ROUND(AVG(n.nota), 2)
                    FROM notas n
                    JOIN avaliacoes av ON av.id_avaliacao = n.avaliacao_id
                    WHERE n.matricula_id = m.id_matricula) AS media
            FROM matriculas m
            JOIN turmas t ON t.id_turma = m.id_turma
            JOIN cursos c ON c.id_curso = t.id_curso
            WHERE m.id_aluno = :id
            ORDER BY t.ano DESC, t.semestre DESC
        """), {"id": aluno_id}).mappings().all()]
    for m in matriculas:
        m["status_media"] = status_media(m["media"])
    return render_template("boletim_aluno.html", aluno=aluno, matriculas=matriculas)


@app.get("/matriculas/<int:matricula_id>/boletim")
def boletim_matricula(matricula_id):
    with get_db() as db:
        cabecalho = db.execute(text("""
            SELECT m.id_matricula, a.id_aluno, a.nome_aluno,
                   c.nome_curso, t.id_turma, t.ano, t.semestre,
                   m.status AS status_matricula
            FROM matriculas m
            JOIN alunos a   ON a.id_aluno = m.id_aluno
            JOIN turmas t   ON t.id_turma = m.id_turma
            JOIN cursos c   ON c.id_curso = t.id_curso
            WHERE m.id_matricula = :id
        """), {"id": matricula_id}).mappings().first()
        if cabecalho is None:
            flash("Matrícula não encontrada.", "warning")
            return redirect(url_for("boletim"))
        notas = db.execute(text("""
            SELECT n.id_nota, av.id_avaliacao, av.titulo, av.tipo,
                   av.data_avaliacao, av.peso, n.nota, n.observacao
            FROM notas n
            JOIN avaliacoes av ON av.id_avaliacao = n.avaliacao_id
            WHERE n.matricula_id = :id
            ORDER BY av.data_avaliacao
        """), {"id": matricula_id}).mappings().all()
        pendentes = db.execute(text("""
            SELECT av.id_avaliacao, av.titulo, av.tipo, av.data_avaliacao, av.peso
            FROM avaliacoes av
            WHERE av.turma_id = :turma
              AND av.id_avaliacao NOT IN (
                  SELECT avaliacao_id FROM notas WHERE matricula_id = :id
              )
            ORDER BY av.data_avaliacao
        """), {"id": matricula_id, "turma": cabecalho["id_turma"]}).mappings().all()
    media = round(sum(float(n["nota"]) for n in notas) / len(notas), 2) if notas else None
    return render_template("boletim_matricula.html", cabecalho=cabecalho,
                           notas=notas, pendentes=pendentes, media=media,
                           status_media=status_media(media))


@app.post("/matriculas/<int:matricula_id>/notas")
def lancar_nota(matricula_id):
    form = request.form
    try:
        nota = float(str(form.get("nota", "")).replace(",", "."))
        if not 0 <= nota <= 10:
            raise ValueError("nota fora do intervalo")
    except (TypeError, ValueError):
        flash("Nota inválida. Informe um valor entre 0 e 10.", "danger")
        return redirect(url_for("boletim_matricula", matricula_id=matricula_id))

    try:
        with get_db() as db:
            db.execute(text("""
                INSERT INTO notas (avaliacao_id, matricula_id, nota, observacao)
                VALUES (:avaliacao_id, :matricula_id, :nota, :obs)
                ON DUPLICATE KEY UPDATE
                    nota = VALUES(nota),
                    observacao = VALUES(observacao)
            """), {
                "avaliacao_id": form.get("avaliacao_id"),
                "matricula_id": matricula_id,
                "nota": nota,
                "obs": form.get("observacao", "").strip() or None,
            })
        flash("Nota lançada/atualizada com sucesso!", "success")
    except IntegrityError:
        flash("Avaliação ou matrícula inválida para esta turma.", "danger")
    except Exception as exc:  # noqa: BLE001
        flash(f"Erro ao lançar nota: {exc}", "danger")
    return redirect(url_for("boletim_matricula", matricula_id=matricula_id))


if __name__ == "__main__":
    debug = (
        os.environ.get("FLASK_DEBUG") == "1"
        or os.environ.get("DEBUG", "").lower() == "true"
    )
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=debug)
