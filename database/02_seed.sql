-- ============================================================================
-- 02_seed.sql — Dados fictícios realistas para testes
-- Banco: CadastroEscolar
-- Ordem respeita as chaves estrangeiras definidas em 01_schema.sql
-- ============================================================================

SET FOREIGN_KEY_CHECKS = 0;

-- --------------------------------------------------------------------------
-- Salas
-- --------------------------------------------------------------------------
INSERT INTO `salas` (`id_sala`, `nome`, `capacidade`, `tipo`) VALUES
(1, 'Sala 101', 40, 'Regular'),
(2, 'Sala 102', 40, 'Regular'),
(3, 'Laboratório de Informática', 30, 'Laboratório'),
(4, 'Auditório', 120, 'Auditório');

-- --------------------------------------------------------------------------
-- Cursos
-- --------------------------------------------------------------------------
INSERT INTO `cursos` (`id_curso`, `nome_curso`, `carga_horaria`, `nivel`, `status`) VALUES
(1, 'Ensino Fundamental II', 800, 'Fundamental', 'Ativo'),
(2, 'Ensino Médio', 1080, 'Medio', 'Ativo'),
(3, 'Técnico em Informática', 1200, 'Tecnico', 'Ativo'),
(4, 'Curso Técnico em Enfermagem', 1200, 'Tecnico', 'Ativo');

-- --------------------------------------------------------------------------
-- Funcionários (professores usados nas turmas)
-- --------------------------------------------------------------------------
INSERT INTO `funcionarios` (`id_funcionario`, `nome_funcionario`, `cpf_funcionario`,
    `telefone_funcionario`, `email_funcionario`, `cargo`, `salario`, `status`) VALUES
(1, 'Maria Silva', '11111111111', '(11) 90000-0001', 'maria.silva@escola.edu.br',
    'PROFESSOR', 4500.00, 'Ativo'),
(2, 'João Pereira', '22222222222', '(11) 90000-0002', 'joao.pereira@escola.edu.br',
    'PROFESSOR', 4800.00, 'Ativo'),
(3, 'Ana Costa', '33333333333', '(11) 90000-0003', 'ana.costa@escola.edu.br',
    'COORDENADOR', 6500.00, 'Ativo');

-- --------------------------------------------------------------------------
-- Alunos
-- --------------------------------------------------------------------------
INSERT INTO `alunos` (`id_aluno`, `nome_aluno`, `nome_pai`, `nome_mae`, `email`,
    `cpf`, `senha`, `data_nascimento`, `rua`, `numero_da_casa`, `bairro`, `cidade`,
    `estado`, `cep`, `telefone_aluno`) VALUES
(1, 'Pedro Santos', 'Carlos Santos', 'Lucia Santos', 'pedro.santos@email.com',
    '11122233344', 'senha123', '2008-03-15', 'Rua das Flores', '123', 'Centro',
    'São Paulo', 'SP', '01001000', '(11) 98888-0001'),
(2, 'Juliana Oliveira', 'Roberto Oliveira', 'Fernanda Oliveira', 'juliana.oliveira@email.com',
    '22233344455', 'senha123', '2007-07-22', 'Avenida Brasil', '456', 'Jardim América',
    'São Paulo', 'SP', '01415000', '(11) 98888-0002'),
(3, 'Lucas Ferreira', 'Marcos Ferreira', 'Patricia Ferreira', 'lucas.ferreira@email.com',
    '33344455566', 'senha123', '2006-11-05', 'Rua XV de Novembro', '789', 'Sé',
    'São Paulo', 'SP', '01013000', '(11) 98888-0003');

-- --------------------------------------------------------------------------
-- Turmas (professor_titular_id referencia funcionarios)
-- --------------------------------------------------------------------------
INSERT INTO `turmas` (`id_turma`, `id_curso`, `turno`, `ano`, `semestre`, `vagas`,
    `id_sala`, `professor_titular_id`, `professor_substituto_id`) VALUES
(1, 2, 'Matutino', 2025, 1, 40, 1, 1, NULL),
(2, 3, 'Noturno', 2025, 1, 30, 3, 2, 1),
(3, 1, 'Matutino', 2025, 1, 40, 2, 1, NULL);

-- --------------------------------------------------------------------------
-- Matrículas (id_aluno + id_turma são únicos)
-- --------------------------------------------------------------------------
INSERT INTO `matriculas` (`id_matricula`, `id_aluno`, `id_turma`, `data_matricula`, `status`) VALUES
(1, 1, 1, '2025-02-01', 'Matriculada'),
(2, 2, 1, '2025-02-01', 'Matriculada'),
(3, 3, 2, '2025-02-03', 'Matriculada'),
(4, 1, 3, '2024-02-01', 'Concluida');

-- --------------------------------------------------------------------------
-- Avaliações
-- --------------------------------------------------------------------------
INSERT INTO `avaliacoes` (`id_avaliacao`, `turma_id`, `curso_id`, `titulo`, `tipo`,
    `data_avaliacao`, `peso`) VALUES
(1, 1, 2, 'Prova de Matemática', 'PROVA', '2025-03-10', 2.00),
(2, 1, 2, 'Trabalho de Redação', 'TRABALHO', '2025-04-05', 1.00),
(3, 2, 3, 'Prova de Lógica de Programação', 'PROVA', '2025-03-15', 2.00);

-- --------------------------------------------------------------------------
-- Notas (avaliacao_id + matricula_id são únicos)
-- --------------------------------------------------------------------------
INSERT INTO `notas` (`id_nota`, `avaliacao_id`, `matricula_id`, `nota`, `observacao`) VALUES
(1, 1, 1, 8.50, NULL),
(2, 1, 2, 7.00, 'Recuperação parcial'),
(3, 2, 1, 9.00, NULL),
(4, 2, 2, 6.50, NULL),
(5, 3, 3, 9.20, NULL);

-- --------------------------------------------------------------------------
-- Usuários (vínculo opcional com aluno/funcionário)
-- --------------------------------------------------------------------------
INSERT INTO `usuarios` (`id_usuario`, `email`, `senha_hash`, `perfil`, `aluno_id`, `funcionario_id`) VALUES
(1, 'admin@escola.edu.br', '$2b$12$exemplo_hash_admin', 'ADMIN', NULL, NULL),
(2, 'maria.silva@escola.edu.br', '$2b$12$exemplo_hash_prof', 'PROFESSOR', NULL, 1),
(3, 'pedro.santos@email.com', '$2b$12$exemplo_hash_aluno', 'ALUNO', 1, NULL);

SET FOREIGN_KEY_CHECKS = 1;
