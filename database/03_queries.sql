-- ============================================================================
-- 03_queries.sql — Consultas analíticas sobre o schema de 01_schema.sql
-- Demonstra JOINs, GROUP BY, agregações e CTEs (MySQL 8.0+)
-- ============================================================================

USE `CadastroEscolar`;

-- --------------------------------------------------------------------------
-- 1. Alunos com turma, curso e média das notas recebidas
-- --------------------------------------------------------------------------
SELECT
    a.id_aluno,
    a.nome_aluno,
    c.nome_curso,
    t.ano,
    t.semestre,
    m.status AS status_matricula,
    ROUND(AVG(n.nota), 2) AS media_notas,
    COUNT(n.id_nota)    AS total_avaliacoes
FROM alunos a
JOIN matriculas m  ON m.id_aluno = a.id_aluno
JOIN turmas t      ON t.id_turma = m.id_turma
JOIN cursos c      ON c.id_curso = t.id_curso
LEFT JOIN notas n  ON n.matricula_id = m.id_matricula
GROUP BY a.id_aluno, a.nome_aluno, c.nome_curso, t.ano, t.semestre, m.status
ORDER BY media_notas DESC;

-- --------------------------------------------------------------------------
-- 2. Ocupação das turmas: matrículas ativas vs. vagas disponíveis
-- --------------------------------------------------------------------------
SELECT
    t.id_turma,
    c.nome_curso,
    t.turno,
    t.vagas,
    COUNT(m.id_matricula) AS matriculas_ativas,
    t.vagas - COUNT(m.id_matricula) AS vagas_restantes
FROM turmas t
JOIN cursos c ON c.id_curso = t.id_curso
LEFT JOIN matriculas m ON m.id_turma = t.id_turma AND m.status = 'Matriculada'
GROUP BY t.id_turma, c.nome_curso, t.turno, t.vagas
HAVING vagas_restantes > 0
ORDER BY vagas_restantes DESC;

-- --------------------------------------------------------------------------
-- 3. CTE: professores com carga de avaliações e média atribuída
-- --------------------------------------------------------------------------
WITH avaliacoes_professor AS (
    SELECT
        f.id_funcionario,
        f.nome_funcionario,
        t.id_turma,
        COUNT(av.id_avaliacao) AS total_avaliacoes,
        ROUND(AVG(n.nota), 2)  AS media_geral_turma
    FROM funcionarios f
    JOIN turmas t          ON t.professor_titular_id = f.id_funcionario
    LEFT JOIN avaliacoes av ON av.turma_id = t.id_turma
    LEFT JOIN notas n      ON n.avaliacao_id = av.id_avaliacao
    GROUP BY f.id_funcionario, f.nome_funcionario, t.id_turma
)
SELECT *
FROM avaliacoes_professor
ORDER BY total_avaliacoes DESC, media_geral_turma DESC;

-- --------------------------------------------------------------------------
-- 4. Ranking de cursos por quantidade de alunos ativos (CTE + window function)
-- --------------------------------------------------------------------------
WITH alunos_por_curso AS (
    SELECT
        c.id_curso,
        c.nome_curso,
        COUNT(DISTINCT m.id_aluno) AS total_alunos
    FROM cursos c
    JOIN turmas t      ON t.id_curso = c.id_curso
    JOIN matriculas m  ON m.id_turma = t.id_turma
    WHERE m.status = 'Matriculada'
    GROUP BY c.id_curso, c.nome_curso
)
SELECT
    nome_curso,
    total_alunos,
    RANK() OVER (ORDER BY total_alunos DESC) AS ranking
FROM alunos_por_curso
ORDER BY ranking;

-- --------------------------------------------------------------------------
-- 5. Distribuição de notas por tipo de avaliação (GROUP BY + CASE)
-- --------------------------------------------------------------------------
SELECT
    av.tipo,
    COUNT(*)                          AS total_notas,
    ROUND(AVG(n.nota), 2)             AS media,
    ROUND(MIN(n.nota), 2)             AS menor_nota,
    ROUND(MAX(n.nota), 2)             AS maior_nota,
    SUM(CASE WHEN n.nota >= 7.0 THEN 1 ELSE 0 END) AS aprovados
FROM notas n
JOIN avaliacoes av ON av.id_avaliacao = n.avaliacao_id
GROUP BY av.tipo
ORDER BY media DESC;
