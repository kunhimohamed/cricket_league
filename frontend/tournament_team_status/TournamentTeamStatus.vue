<template>
	<div class="team-status">
		<div class="status-filters">
			<div ref="tournamentField" class="status-filter"></div>
			<div ref="collegeField" class="status-filter"></div>
			<span v-if="tournament && !loading" class="status-count">
				{{ __("{0} Teams · {1} Players", [teams.length, playerCount]) }}
			</span>
		</div>

		<div v-if="!tournament" class="status-empty">
			{{ __("Select a Tournament to view its teams") }}
		</div>
		<div v-else-if="loading" class="status-empty">{{ __("Loading...") }}</div>
		<div v-else-if="!teams.length" class="status-empty">{{ __("No teams found") }}</div>

		<div v-else class="team-grid">
			<div v-for="team in teams" :key="team.name" class="team-card">
				<div class="team-card-header">
					<div class="team-title">
						<a :href="`/app/tournament-team/${team.name}`" class="team-name">{{ team.college }}</a>
						<span v-if="team.college_code" class="team-code">{{ team.college_code }}</span>
					</div>
					<div class="team-meta">
						<span>{{ __("{0} Players", [team.players.length]) }}</span>
						<span v-if="eidIssues(team)" class="team-issues">
							{{ __("{0} EID not valid", [eidIssues(team)]) }}
						</span>
					</div>
				</div>

				<div v-if="!team.players.length" class="team-no-players">{{ __("No players added") }}</div>
				<table v-else class="team-table">
					<thead>
						<tr>
							<th class="col-idx">#</th>
							<th>{{ __("Player") }}</th>
							<th class="col-jersey">{{ __("Jersey Number") }}</th>
							<th>{{ __("EID Expiry") }}</th>
						</tr>
					</thead>
					<tbody>
						<tr v-for="(p, i) in team.players" :key="p.player">
							<td class="col-idx">{{ i + 1 }}</td>
							<td>
								<a :href="`/app/player/${p.player}`" class="player-name">{{ p.player_name }}</a>
								<div v-if="p.player_role" class="player-role">{{ __(p.player_role) }}</div>
							</td>
							<td class="col-jersey">{{ p.jersey_number || "" }}</td>
							<td>
								<span :class="['eid-date', { expired: p.eid_status === 'Expired' }]">
									{{ formatDate(p.eid_expiry_date) }}
								</span>
								<span :class="['indicator-pill', 'eid-pill', statusColor[p.eid_status]]">
									{{ __(p.eid_status) }}
								</span>
							</td>
						</tr>
					</tbody>
				</table>
			</div>
		</div>
	</div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";

const tournamentField = ref(null);
const collegeField = ref(null);
const tournament = ref("");
const college = ref("");
const teams = ref([]);
// Colleges registered in the selected tournament, used to narrow the College filter
const tournamentColleges = ref([]);
const loading = ref(false);

const statusColor = { Valid: "green", Expired: "red", Missing: "orange" };

const playerCount = computed(() => teams.value.reduce((n, t) => n + t.players.length, 0));

function eidIssues(team) {
	return team.players.filter((p) => p.eid_status !== "Valid").length;
}

function formatDate(d) {
	return d ? frappe.datetime.str_to_user(d) : "";
}

async function load() {
	if (!tournament.value) {
		teams.value = [];
		return;
	}
	loading.value = true;
	try {
		const r = await frappe.call({
			method: "cricket_league.api.get_tournament_team_status",
			args: { tournament: tournament.value, college: college.value || null },
		});
		teams.value = r.message || [];
		if (!college.value) {
			tournamentColleges.value = teams.value.map((t) => t.college);
		}
	} finally {
		loading.value = false;
	}
}

onMounted(() => {
	const tournamentControl = frappe.ui.form.make_control({
		parent: tournamentField.value,
		df: {
			fieldtype: "Link",
			options: "Tournament",
			fieldname: "tournament",
			placeholder: __("Tournament"),
			reqd: 1,
			change() {
				const value = tournamentControl.get_value() || "";
				if (value !== tournament.value) {
					tournament.value = value;
					tournamentColleges.value = [];
					// The picked college may not be in the new tournament
					if (college.value) {
						college.value = "";
						collegeControl.set_value("");
					}
					load();
				}
			},
		},
		render_input: true,
	});

	const collegeControl = frappe.ui.form.make_control({
		parent: collegeField.value,
		df: {
			fieldtype: "Link",
			options: "College",
			fieldname: "college",
			placeholder: __("Filter by College"),
			get_query() {
				if (!tournament.value) return {};
				// [""] so a tournament without teams offers no colleges instead of all of them
				const colleges = tournamentColleges.value.length ? tournamentColleges.value : [""];
				return { filters: { name: ["in", colleges] } };
			},
			change() {
				const value = collegeControl.get_value() || "";
				if (value !== college.value) {
					college.value = value;
					load();
				}
			},
		},
		render_input: true,
	});
});
</script>

<style scoped>
.team-status {
	padding: var(--padding-md, 15px);
}
.status-filters {
	display: flex;
	flex-wrap: wrap;
	align-items: center;
	gap: 16px;
	margin-bottom: 16px;
}
.status-filter {
	width: 240px;
}
.status-filter :deep(.frappe-control) {
	margin-bottom: 0;
}
.status-count {
	margin-left: auto;
	color: var(--text-muted);
	font-size: var(--text-sm, 13px);
}
.status-empty {
	padding: 48px 0;
	text-align: center;
	color: var(--text-muted);
}

.team-grid {
	display: grid;
	grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
	gap: 16px;
}
.team-card {
	background: var(--card-bg);
	border: 1px solid var(--border-color);
	border-radius: var(--border-radius-lg, 10px);
	overflow: hidden;
}
.team-card-header {
	padding: 12px 16px;
	border-bottom: 1px solid var(--border-color);
	background: var(--subtle-fg, var(--control-bg));
}
.team-title {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 8px;
}
.team-name {
	font-weight: 600;
	font-size: var(--text-base, 14px);
	color: var(--heading-color, var(--text-color));
}
.team-code {
	flex-shrink: 0;
	padding: 2px 8px;
	border-radius: 999px;
	border: 1px solid var(--border-color);
	background: var(--card-bg);
	font-size: var(--text-xs, 11px);
	font-weight: 600;
	letter-spacing: 0.04em;
	color: var(--text-muted);
}
.team-meta {
	display: flex;
	gap: 12px;
	margin-top: 4px;
	font-size: var(--text-sm, 13px);
	color: var(--text-muted);
}
.team-issues {
	color: var(--red-500, #e24c4c);
}
.team-no-players {
	padding: 24px 16px;
	text-align: center;
	color: var(--text-muted);
}

.team-table {
	width: 100%;
	font-size: var(--text-sm, 13px);
}
.team-table th {
	padding: 8px 16px;
	text-align: left;
	font-weight: 500;
	color: var(--text-muted);
	border-bottom: 1px solid var(--border-color);
}
.team-table td {
	padding: 8px 16px;
	vertical-align: middle;
	border-bottom: 1px solid var(--border-color);
}
.team-table tbody tr:last-child td {
	border-bottom: none;
}
.col-idx {
	width: 36px;
	color: var(--text-muted);
}
.col-jersey {
	width: 120px;
	text-align: right;
	white-space: nowrap;
	font-variant-numeric: tabular-nums;
}
.player-name {
	color: var(--text-color);
	font-weight: 500;
}
.player-role {
	font-size: var(--text-xs, 11px);
	color: var(--text-muted);
}
.eid-date {
	margin-right: 6px;
}
.eid-date.expired {
	color: var(--red-500, #e24c4c);
}
.eid-pill {
	font-size: var(--text-xs, 11px);
}
</style>
