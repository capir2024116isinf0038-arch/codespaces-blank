from fastapi import FastAPI, Depends, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from sqlalchemy.orm import Session, joinedload

from database import get_session
from models import Livro, Categoria

app = FastAPI()

# templates
templates = Jinja2Templates(directory="templates")

# CSS / arquivos estáticos
app.mount("/static", StaticFiles(directory="static"), name="static")


# =========================
# LISTAR LIVROS
# =========================
@app.get("/")
def listar_livros(request: Request, db: Session = Depends(get_session)):
    livros = (
        db.query(Livro)
        .options(joinedload(Livro.categoria))
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="lista.html",
        context={"livros": livros},
    )


# =========================
# FORMULÁRIO
# =========================
@app.get("/novo")
def novo_livro(request: Request, db: Session = Depends(get_session)):
    categorias = db.query(Categoria).all()

    return templates.TemplateResponse(
        request=request,
        name="form.html",
        context={"categorias": categorias},
    )


# =========================
# SALVAR LIVRO
# =========================
@app.post("/novo")
def salvar_livro(
    titulo: str = Form(...),
    autor: str = Form(...),
    editora: str = Form(...),
    ano: int = Form(...),
    descricao: str = Form(...),
    categoria_id: int = Form(...),
    db: Session = Depends(get_session),
):

    livro = Livro(
        titulo=titulo,
        autor=autor,
        editora=editora,
        ano=ano,
        descricao=descricao,
        categoria_id=categoria_id,
    )

    db.add(livro)
    db.commit()

    return RedirectResponse("/", status_code=303)

@app.get("/editar/{livro_id}")
def editar_livro(livro_id: int, request: Request, db: Session = Depends(get_session)):
    livro = db.query(Livro).get(livro_id)
    categorias = db.query(Categoria).all()

    return templates.TemplateResponse(
        request=request,
        name="form.html",
        context={
            "livro": livro,
            "categorias": categorias,
        },
    )
@app.post("/editar/{livro_id}")
def atualizar_livro(
    livro_id: int,
    titulo: str = Form(...),
    autor: str = Form(...),
    editora: str = Form(...),
    ano: int = Form(...),
    descricao: str = Form(...),
    categoria_id: int = Form(...),
    db: Session = Depends(get_session),
):

    livro = db.query(Livro).get(livro_id)

    livro.titulo = titulo
    livro.autor = autor
    livro.editora = editora
    livro.ano = ano
    livro.descricao = descricao
    livro.categoria_id = categoria_id

    db.commit()

    return RedirectResponse("/", status_code=303)

@app.get("/excluir/{livro_id}")
def excluir_livro(livro_id: int, db: Session = Depends(get_session)):

    livro = db.query(Livro).get(livro_id)

    db.delete(livro)
    db.commit()

    return RedirectResponse("/", status_code=303)