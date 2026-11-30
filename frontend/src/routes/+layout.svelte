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
	import ThemeControls from '#lib/components/ThemeControls.svelte';
	import Toasts from '#lib/components/Toasts.svelte';
	import { initials } from '#lib/format.ts';
	import { mayOpen, publicPaths, session } from '#lib/session.svelte.ts';
	import { theme } from '#lib/theme.svelte.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import type { Role } from '#lib/types.ts';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();

	onMount(() => {
		theme.start();
		session.load();
	});

	// Recolour the page whenever the theme, the mode or the device setting changes.
	$effect(() => {
		theme.seed;
		theme.isDark;
		theme.apply();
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
			{ href: '/proposals', label: 'My proposals', icon: 'description' },
			{ href: '/assignments', label: 'My work', icon: 'work' },
			{ href: '/payments', label: 'Payments', icon: 'payments' },
			{ href: '/disputes', label: 'Disputes', icon: 'gavel' },
			{ href: '/profile', label: 'Profile', icon: 'person' }
		],
		client: [
			{ href: '/dashboard', label: 'Dashboard', icon: 'dashboard' },
			{ href: '/my-projects', label: 'My projects', icon: 'folder' },
			{ href: '/projects/new', label: 'Post a project', icon: 'add_circle' },
			{ href: '/freelancers', label: 'Find freelancers', icon: 'group' },
			{ href: '/payments', label: 'Payments', icon: 'payments' },
			{ href: '/disputes', label: 'Disputes', icon: 'gavel' },
			{ href: '/profile', label: 'Profile', icon: 'person' }
		],
		admin: [
			{ href: '/dashboard', label: 'Dashboard', icon: 'dashboard' },
			{ href: '/admin/accounts', label: 'Accounts', icon: 'manage_accounts' },
			{ href: '/admin/catalogue', label: 'Skills and services', icon: 'category' },
			{ href: '/admin/projects', label: 'Projects', icon: 'folder' },
			{ href: '/admin/proposals', label: 'Proposals', icon: 'description' },
			{ href: '/admin/payments', label: 'Payments', icon: 'payments' },
			{ href: '/admin/disputes', label: 'Disputes', icon: 'gavel' },
			{ href: '/reports', label: 'Reports', icon: 'monitoring' }
		],
		manager: [
			{ href: '/dashboard', label: 'Dashboard', icon: 'dashboard' },
			{ href: '/reports', label: 'Overview', icon: 'monitoring' },
			{ href: '/reports/freelancers', label: 'Freelancers', icon: 'group' },
			{ href: '/reports/clients', label: 'Clients', icon: 'business' },
			{ href: '/reports/services', label: 'Services', icon: 'design_services' },
			{ href: '/reports/payments', label: 'Payments', icon: 'receipt_long' },
			{ href: '/projects', label: 'All projects', icon: 'folder' }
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
	<title>Tandem AI</title>
</svelte:head>

<svelte:window onkeydown={(event) => { if (event.key === 'Escape') drawerOpen = false; }} />

{#if !session.loaded}
	<div class="loading" aria-live="polite">
		<md-circular-progress indeterminate aria-label="Loading"></md-circular-progress>
	</div>
{:else if isPublic || !session.user}
	<div class="public">
		<header class="top-bar">
			<a class="brand" href="/"><md-icon aria-hidden="true">hub</md-icon>Tandem AI</a>
			<div class="row bar-actions">
				<ThemeControls />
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
					<ThemeControls />
				</div>
			</header>
			<main>
				{#if allowed}{@render children()}{/if}
			</main>
		</div>
	</div>
{/if}

<Toasts />

<style>
	.loading {
		display: grid;
		place-items: center;
		min-height: 60vh;
	}

	/* title-large */
	.brand {
		display: inline-flex;
		align-items: center;
		gap: var(--space-3);
		font-size: 1.375rem;
		line-height: 1.75rem;
		font-weight: 500;
		text-decoration: none;
		color: var(--md-sys-color-on-surface);
	}
	.brand md-icon {
		color: var(--md-sys-color-primary);
		--md-icon-size: 28px;
	}

	/* ----- Top app bar (64px tall, surface colour) ----- */
	.top-bar {
		display: flex;
		align-items: center;
		gap: var(--space-2);
		min-height: 4rem;
		padding: var(--space-2) clamp(1rem, 3vw, 1.5rem);
		background: var(--md-sys-color-surface);
	}
	.bar-actions {
		margin-left: auto;
	}
	.app-bar {
		position: sticky;
		top: 0;
		z-index: 10;
	}

	/* ----- Logged-in shell ----- */
	.shell {
		display: grid;
		grid-template-columns: var(--drawer-width) minmax(0, 1fr);
		min-height: 100vh;
	}

	/* Standard navigation drawer: surface-container-low, 28px item pills. */
	.drawer {
		background: var(--md-sys-color-surface-container-low);
		display: flex;
		flex-direction: column;
		padding: var(--space-3);
		position: sticky;
		top: 0;
		height: 100vh;
		overflow-y: auto;
	}
	.drawer .brand {
		padding: var(--space-3) var(--space-4) var(--space-5);
	}
	nav ul {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.nav-item {
		position: relative;
		display: flex;
		align-items: center;
		gap: var(--space-3);
		height: 3.5rem;
		padding: 0 var(--space-5) 0 var(--space-4);
		border-radius: var(--shape-full);
		color: var(--md-sys-color-on-surface-variant);
		text-decoration: none;
		/* label-large */
		font-size: 0.875rem;
		line-height: 1.25rem;
		font-weight: 500;
		letter-spacing: 0.007em;
		--md-ripple-hover-color: var(--md-sys-color-on-surface);
		--md-ripple-pressed-color: var(--md-sys-color-on-secondary-container);
	}
	/* The active destination gets the Material "active indicator". */
	.nav-item.active {
		background: var(--md-sys-color-secondary-container);
		color: var(--md-sys-color-on-secondary-container);
	}
	.nav-item .filled {
		font-variation-settings: 'FILL' 1;
	}
	.who {
		margin-top: auto;
		display: flex;
		flex-direction: column;
		gap: var(--space-3);
		padding: var(--space-3) var(--space-2) var(--space-2);
	}
	.who-row {
		display: flex;
		align-items: center;
		gap: var(--space-3);
		padding: var(--space-2) var(--space-2) 0;
	}
	.avatar {
		width: 2.5rem;
		height: 2.5rem;
		border-radius: 50%;
		background: var(--md-sys-color-primary-container);
		color: var(--md-sys-color-on-primary-container);
		display: grid;
		place-items: center;
		font-size: 0.875rem;
		font-weight: 500;
		flex: none;
	}
	.who-text {
		display: flex;
		flex-direction: column;
		min-width: 0;
	}
	.who-name {
		font-size: 0.875rem;
		line-height: 1.25rem;
		font-weight: 500;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.who-role {
		font-size: 0.75rem;
		line-height: 1rem;
		color: var(--md-sys-color-on-surface-variant);
	}

	.main-column {
		min-width: 0;
	}
	main {
		padding: var(--space-2) clamp(1rem, 3vw, 2rem) var(--space-7);
		max-width: 80rem;
		width: 100%;
	}

	/* On wide screens the drawer is always there, so the bar needs no menu button or brand. */
	.menu-button,
	.bar-brand,
	.scrim {
		display: none;
	}

	/* ----- Small screens: a modal drawer that slides over the page ----- */
	@media (max-width: 60rem) {
		.shell {
			grid-template-columns: minmax(0, 1fr);
		}
		.menu-button {
			display: inline-flex;
		}
		.bar-brand {
			display: inline-flex;
		}
		.drawer {
			position: fixed;
			z-index: 30;
			left: 0;
			top: 0;
			width: min(var(--drawer-width), 85vw);
			border-radius: 0 var(--shape-lg) var(--shape-lg) 0;
			transform: translateX(-105%);
			visibility: hidden;
			transition: transform 250ms cubic-bezier(0.2, 0, 0, 1), visibility 250ms;
		}
		.drawer.open {
			transform: none;
			visibility: visible;
		}
		.scrim {
			display: block;
			position: fixed;
			inset: 0;
			z-index: 20;
			background: var(--md-sys-color-scrim, #000);
			opacity: 0;
			pointer-events: none;
			transition: opacity 250ms;
		}
		.scrim.show {
			opacity: 0.32;
			pointer-events: auto;
		}
	}
</style>
