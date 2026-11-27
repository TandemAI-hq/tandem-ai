<script lang="ts">
	// Administrators manage freelancer, client and staff accounts.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Badge from '#lib/components/Badge.svelte';
	import Button from '#lib/components/Button.svelte';
	import Confirm from '#lib/components/Confirm.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Field from '#lib/components/Field.svelte';
	import Select from '#lib/components/Select.svelte';
	import { date } from '#lib/format.ts';
	import { session } from '#lib/session.svelte.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import type { Row } from '#lib/types.ts';

	let accounts = $state<Row[] | null>(null);
	let error = $state('');
	let role = $state('');
	let q = $state('');
	let deactivating = $state<Row | null>(null);

	const roleNames: Record<string, string> = { freelancer: 'Freelancer', client: 'Client', admin: 'Administrator', manager: 'Manager' };

	async function load(event?: SubmitEvent) {
		event?.preventDefault();
		try {
			accounts = await api.get<Row[]>('/admin/accounts', { role, q });
		} catch (caught) {
			error = errorMessage(caught);
		}
	}

	async function setActive(account: Row, isActive: boolean) {
		try {
			await api.put(`/admin/accounts/${account.account_id}/active`, { is_active: isActive });
			toast.success(`${account.display_name} ${isActive ? 'reactivated' : 'deactivated'}.`);
		} catch (caught) {
			toast.error(errorMessage(caught));
		}
		await load();
	}

	onMount(load);
</script>

<PageHeader title="Accounts" description="Deactivating an account logs the person out at once and stops them logging in. Nothing is deleted." />

<div class="stack">
	<form class="panel filters" onsubmit={load}>
		<div>
			<Field label="Name or email" type="search" icon="search" bind:value={q} />
		</div>
		<div>
			<Select label="Role" bind:value={role} options={[{ value: '', label: 'Any role' }, { value: 'freelancer', label: 'Freelancer' }, { value: 'client', label: 'Client' }, { value: 'admin', label: 'Administrator' }, { value: 'manager', label: 'Manager' }]} onchange={() => load()} />
		</div>
		<div class="row"><Button variant="primary" type="submit">Search</Button></div>
	</form>

	{#if error}<p class="form-error" role="alert">{error}</p>{/if}

	<section class="panel panel-flush">
		{#if accounts === null}
			<p class="muted pad">Loading…</p>
		{:else if accounts.length === 0}
			<EmptyState title="No accounts match" text="Try a different name, email or role." />
		{:else}
			<div class="table-wrap">
				<table>
					<thead>
						<tr>
							<th scope="col">Account</th>
							<th scope="col">Role</th>
							<th scope="col">Joined</th>
							<th scope="col">Status</th>
							<th scope="col"><span class="visually-hidden">Actions</span></th>
						</tr>
					</thead>
					<tbody>
						{#each accounts as account (account.account_id)}
							<tr>
								<td>
									<strong>{account.display_name}</strong>
									<span class="cell-sub">{account.email}</span>
								</td>
								<td>{roleNames[account.role]}</td>
								<td class="nowrap">{date(account.created_at)}</td>
								<td><Badge status={account.is_active ? 'Active' : 'Deactivated'} /></td>
								<td class="num">
									{#if account.account_id === session.user?.account_id}
										<span class="muted small">This is you</span>
									{:else if account.is_active}
										<Button variant="danger" small onclick={() => (deactivating = account)}>Deactivate</Button>
									{:else}
										<Button small onclick={() => setActive(account, true)}>Reactivate</Button>
									{/if}
								</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		{/if}
	</section>
</div>

<Confirm
	bind:open={() => deactivating !== null, (open) => { if (!open) deactivating = null; }}
	title="Deactivate this account?"
	message="{deactivating?.display_name} will be logged out and unable to log in until an administrator reactivates the account."
	confirmLabel="Deactivate account"
	cancelLabel="Keep active"
	onconfirm={async () => { if (deactivating) await setActive(deactivating, false); }}
/>

<style>
	.pad {
		padding: var(--space-5);
	}
</style>
