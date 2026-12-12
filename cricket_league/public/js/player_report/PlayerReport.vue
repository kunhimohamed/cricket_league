<template>
	<div class="player-report">
		<div class="report-filters">
			<div ref="collegeField" class="college-filter"></div>
			<span class="text-muted report-count">{{ __("{0} players", [players.length]) }}</span>
		</div>

		<div v-if="loading" class="text-muted report-empty">{{ __("Loading...") }}</div>
		<div v-else-if="!players.length" class="text-muted report-empty">
			{{ __("No players found") }}
		</div>
		<div v-else class="table-responsive">
			<table class="table table-bordered table-hover">
				<thead>
					<tr>
						<th>#</th>
						<th>{{ __("Player Name") }}</th>
						<th>{{ __("College") }}</th>
						<th>{{ __("Pass Year") }}</th>
						<th>{{ __("EID") }}</th>
						<th>{{ __("EID Expiry") }}</th>
						<th class="text-right">{{ __("Jersey No.") }}</th>
						<th>{{ __("Jersey Size") }}</th>
					</tr>
				</thead>
				<tbody>
					<tr v-for="(p, i) in players" :key="p.name">
						<td>{{ i + 1 }}</td>
						<td>
							<a :href="`/app/player/${p.name}`">{{ p.player_name }}</a>
						</td>
						<td>{{ p.college }}</td>
						<td>{{ p.college_pass_year || "" }}</td>
						<td>{{ p.eid || "" }}</td>
						<td :class="{ 'text-danger': isExpired(p.eid_expiry_date) }">
							{{ formatDate(p.eid_expiry_date) }}
						</td>
						<td class="text-right">{{ p.jersey_number ?? "" }}</td>
						<td>{{ p.jersey_size || "" }}</td>
					</tr>
				</tbody>
			</table>
		</div>
	</div>
</template>

<script setup>
import { ref, onMounted } from "vue";

const collegeField = ref(null);
const college = ref("");
const players = ref([]);
const loading = ref(false);

async function load() {
	loading.value = true;
	try {
		const r = await frappe.call({
			method: "cricket_league.api.get_player_report",
			args: { college: college.value || null },
		});
		players.value = r.message || [];
	} finally {
		loading.value = false;
	}
}

function formatDate(d) {
	return d ? frappe.datetime.str_to_user(d) : "";
}

function isExpired(d) {
	return d && d < frappe.datetime.get_today();
}

onMounted(() => {
	// Reuse Frappe's Link control so the filter gets standard college autocomplete
	const control = frappe.ui.form.make_control({
		parent: collegeField.value,
		df: {
			fieldtype: "Link",
			options: "College",
			fieldname: "college",
			placeholder: __("Filter by College"),
			change() {
				const value = control.get_value() || "";
				if (value !== college.value) {
					college.value = value;
					load();
				}
			},
		},
		render_input: true,
	});
	load();
});
</script>

<style scoped>
.player-report {
	padding: var(--padding-md, 15px);
}
.report-filters {
	display: flex;
	align-items: center;
	gap: 16px;
	margin-bottom: 12px;
}
.college-filter {
	width: 260px;
}
.college-filter :deep(.frappe-control) {
	margin-bottom: 0;
}
.report-empty {
	padding: 40px 0;
	text-align: center;
}
</style>
