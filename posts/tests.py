from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Post


class PostModelTests(TestCase):
    def test_str_retorna_titulo(self):
        post = Post.objects.create(title='Meu primeiro post', content='Conteudo')

        self.assertEqual(str(post), 'Meu primeiro post')

    def test_published_at_e_preenchido_automaticamente(self):
        antes = timezone.now()
        post = Post.objects.create(title='Automatico', content='Conteudo')

        self.assertIsNotNone(post.published_at)
        self.assertGreaterEqual(post.published_at, antes)


class PostViewTests(TestCase):
    def setUp(self):
        self.agora = timezone.now()
        self.post_antigo = Post.objects.create(
            title='Post antigo',
            content='Conteudo antigo',
            published_at=self.agora - timedelta(days=2),
        )
        self.post_novo = Post.objects.create(
            title='Post novo',
            content='Conteudo novo',
            published_at=self.agora,
        )

    def test_lista_posts_em_ordem_do_mais_recente_para_o_mais_antigo(self):
        resposta = self.client.get(reverse('posts:list'))

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(list(resposta.context['posts']), [self.post_novo, self.post_antigo])
        self.assertContains(resposta, 'Post novo')
        self.assertContains(resposta, 'Post antigo')

    def test_lista_vazia_mostra_mensagem(self):
        Post.objects.all().delete()

        resposta = self.client.get(reverse('posts:list'))

        self.assertContains(resposta, 'Nenhuma postagem.')

    def test_detalhe_exibe_titulo_e_conteudo(self):
        resposta = self.client.get(reverse('posts:detail', args=[self.post_novo.pk]))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Post novo')
        self.assertContains(resposta, 'Conteudo novo')

    def test_detalhe_inexistente_retorna_404(self):
        resposta = self.client.get(reverse('posts:detail', args=[99999]))

        self.assertEqual(resposta.status_code, 404)

    def test_formulario_de_criacao_abre(self):
        resposta = self.client.get(reverse('posts:create'))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Nova postagem')

    def test_criar_post_salva_e_redireciona_para_lista(self):
        resposta = self.client.post(
            reverse('posts:create'),
            {'title': 'Criado pelo formulario', 'content': 'Texto do post criado'},
        )

        self.assertRedirects(resposta, reverse('posts:list'))
        post = Post.objects.get(title='Criado pelo formulario')
        self.assertEqual(post.content, 'Texto do post criado')

    def test_criar_post_invalido_nao_salva(self):
        resposta = self.client.post(
            reverse('posts:create'),
            {'title': '', 'content': ''},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Post.objects.count(), 2)
        self.assertTrue(resposta.context['form'].errors)

    def test_formulario_de_edicao_abre_com_dados_do_post(self):
        resposta = self.client.get(reverse('posts:update', args=[self.post_novo.pk]))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Editar postagem')
        self.assertContains(resposta, 'Post novo')

    def test_editar_post_atualiza_e_redireciona_para_lista(self):
        resposta = self.client.post(
            reverse('posts:update', args=[self.post_novo.pk]),
            {'title': 'Post atualizado', 'content': 'Conteudo atualizado'},
        )

        self.assertRedirects(resposta, reverse('posts:list'))
        self.post_novo.refresh_from_db()
        self.assertEqual(self.post_novo.title, 'Post atualizado')
        self.assertEqual(self.post_novo.content, 'Conteudo atualizado')

    def test_confirmacao_de_exclusao_abre(self):
        resposta = self.client.get(reverse('posts:delete', args=[self.post_novo.pk]))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Tem certeza de que deseja excluir')
        self.assertContains(resposta, 'Post novo')

    def test_excluir_post_remove_e_redireciona_para_lista(self):
        resposta = self.client.post(reverse('posts:delete', args=[self.post_novo.pk]))

        self.assertRedirects(resposta, reverse('posts:list'))
        self.assertFalse(Post.objects.filter(pk=self.post_novo.pk).exists())
        self.assertTrue(Post.objects.filter(pk=self.post_antigo.pk).exists())
