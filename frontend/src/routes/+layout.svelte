<script lang="ts">
	// The frame around every page: checks who is logged in, keeps people on
	// pages their role may use, applies the Material theme, and draws the
	// navigation drawer and the top app bar.
	import '../app.css';
	import '#lib/material.ts';
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { onMount } from 'svelte';
	import favicon from '#lib/assets/favicon.svg';
	import Button from '#lib/components/Button.svelte';
	import IconButton from '#lib/components/IconButton.svelte';
	import Toasts from '#lib/components/Toasts.svelte';
	import { initials } from '#lib/format.ts';
	import { mayOpen, publicPaths, session } from '#lib/session.svelte.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import type { Role } from '#lib/types.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	onMount(() => {
		session.load();
	});

	let path = $derived(page.url.pathname);
	let isPublic = $derived(publicPaths.includes(path));
	let allowed = $derived(isPublic || (session.user !== null && mayOpen(path, session.user.role)));

	// Send people to the right place when they are somewhere they should not be.
	$effect(() => {
		if (!session.loaded) return;
		if (!session.user && !isPublic) {
			goto('/login');
		} else if (session.user && (path === '/login' || path === '/register')) {
			goto('/dashboard');
		} else if (session.user && !mayOpen(path, session.user.role)) {
			toast.error('That page is not available to your account.');
			goto('/dashboard');
		}
	});

	interface NavItem {
		href: string;
		label: string;
		icon: string;
	}

	const navigation: Record<Role, NavItem[]> = {
		freelancer: [
			{ href: '/dashboard', label: 'Dashboard', icon: 'dashboard' },
			{ href: '/projects', label: 'Find projects', icon: 'search' },
		],
		client: [
			{ href: '/dashboard', label: 'Dashboard', icon: 'dashboard' },
		],
		admin: [
			{ href: '/dashboard', label: 'Dashboard', icon: 'dashboard' },
		],
		manager: [
			{ href: '/dashboard', label: 'Dashboard', icon: 'dashboard' },
		]
	};

	const roleNames: Record<Role, string> = {
		freelancer: 'Freelancer',
		client: 'Client',
		admin: 'Administrator',
		manager: 'Manager'
	};

	let items = $derived(session.user ? navigation[session.user.role] : []);

	// The longest matching link is the current one, so /projects/new does not
	// also light up a link to /projects.
	let currentHref = $derived(
		items
			.filter((item) => path === item.href || path.startsWith(item.href + '/'))
			.sort((a, b) => b.href.length - a.href.length)[0]?.href
	);

	// On small screens the drawer slides over the page and is closed by default.
	let drawerOpen = $state(false);
	$effect(() => {
		path; // close the drawer whenever the page changes
		drawerOpen = false;
	});
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
	<title>Freelance platform</title>
</svelte:head>

{#if !session.loaded}
	<div class="loading" aria-live="polite">
		<md-circular-progress indeterminate aria-label="Loading"></md-circular-progress>
	</div>
{:else if isPublic || !session.user}
	<div class="public">
		<header class="top-bar">
			<a class="brand" href="/"><md-icon aria-hidden="true">hub</md-icon>Tandem AI</a>
			<div class="row bar-actions">
				{#if session.user}
					<Button variant="tonal" href="/dashboard">Go to dashboard</Button>
				{:else}
					<Button variant="quiet" href="/login">Log in</Button>
					<Button variant="primary" href="/register">Create an account</Button>
				{/if}
			</div>
		</header>
		{#if isPublic}{@render children()}{/if}
	</div>
{:else}
	<div class="shell">
		<!-- Dark layer behind the drawer on small screens; a click on it closes the drawer. -->
		<div class="scrim" class:show={drawerOpen} onclick={() => (drawerOpen = false)} aria-hidden="true"></div>

		<!-- The Material 3 navigation drawer. -->
		<aside class="drawer" class:open={drawerOpen}>
			<a class="brand" href="/dashboard"><md-icon aria-hidden="true">hub</md-icon>Tandem AI</a>
			<nav id="main-nav" aria-label="Main">
				<ul>
					{#each items as item}
						{@const active = item.href === currentHref}
						<li>
							<a href={item.href} class="nav-item" class:active aria-current={active ? 'page' : undefined}>
								<md-ripple></md-ripple>
								<md-icon aria-hidden="true" class:filled={active}>{item.icon}</md-icon>
								<span>{item.label}</span>
							</a>
						</li>
					{/each}
				</ul>
			</nav>
			<div class="who">
				<md-divider></md-divider>
				<div class="who-row">
					<span class="avatar" aria-hidden="true">{initials(session.user.display_name)}</span>
					<div class="who-text">
						<span class="who-name">{session.user.display_name}</span>
						<span class="who-role">{roleNames[session.user.role]}</span>
					</div>
				</div>
				<Button variant="secondary" icon="logout" onclick={() => session.logout()}>Log out</Button>
			</div>
		</aside>

		<div class="main-column">
			<!-- The top app bar. -->
			<header class="top-bar app-bar">
				<span class="menu-button">
					<IconButton icon="menu" label="Open the menu" aria-expanded={drawerOpen} aria-controls="main-nav" onclick={() => (drawerOpen = true)} />
				</span>
				<a class="brand bar-brand" href="/dashboard">Tandem AI</a>
				<div class="row bar-actions">
				</div>
			</header>
			<main>
				{#if allowed}{@render children()}{/if}
			</main>
		</div>
	</div>
{/if}

<Toasts />
