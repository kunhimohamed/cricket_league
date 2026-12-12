<template>
	<div class="player-report">
		<!-- Desk controls stay outside .cl-tw so frappe-ui's scoped reset doesn't restyle them -->
		<div class="report-filters">
			<div ref="collegeField" class="report-filter"></div>
			<div ref="playerField" class="report-filter"></div>
			<div ref="eidStatusField" class="report-filter"></div>
			<div ref="validityDateField" class="report-filter"></div>
			<div class="cl-tw report-actions">
				<span class="text-sm text-ink-gray-5">{{ __("{0} of {1}", [players.length, total]) }}</span>
				<Button
					:label="__('Excel')"
					:title="__('Download Excel')"
					:disabled="loading || !players.length"
					@click="downloadExcel"
				>
					<template #prefix>
						<span class="flex text-ink-green-5 [&>svg]:size-4" v-html="excelIcon"></span>
					</template>
				</Button>
			</div>
		</div>

		<div class="cl-tw">
			<div v-if="loading" class="py-10 text-center text-base text-ink-gray-5">
				{{ __("Loading...") }}
			</div>
			<div v-else-if="!players.length" class="py-10 text-center text-base text-ink-gray-5">
				{{ __("No players found") }}
			</div>
			<div v-else class="overflow-x-auto rounded-lg border border-outline-gray-2">
				<table class="w-full text-base text-ink-gray-8">
					<thead class="bg-surface-gray-2 text-left text-sm text-ink-gray-5">
						<tr>
							<th v-for="col in columns" :key="col.label" :class="['px-3 py-2 font-medium', col.class]">
								{{ __(col.label) }}
							</th>
						</tr>
					</thead>
					<tbody>
						<tr
							v-for="(p, i) in players"
							:key="p.name"
							class="border-t border-outline-gray-1 hover:bg-surface-gray-1"
						>
							<td class="px-3 py-2 text-ink-gray-5">{{ i + 1 }}</td>
							<td class="px-3 py-2 font-medium">
								<a :href="`/app/player/${p.name}`" class="hover:underline">{{ p.player_name }}</a>
							</td>
							<td class="px-3 py-2">{{ p.college_code || "" }}</td>
							<td class="px-3 py-2">{{ p.college }}</td>
							<td class="px-3 py-2">{{ p.college_pass_year || "" }}</td>
							<td class="px-3 py-2">{{ p.eid || "" }}</td>
							<td :class="['px-3 py-2', { 'text-ink-red-4': p.eid_status === 'Expired' }]">
								{{ formatDate(p.eid_expiry_date) }}
							</td>
							<td class="px-3 py-2">
								<Badge :theme="statusTheme[p.eid_status]" :label="__(p.eid_status)" />
							</td>
							<td class="px-3 py-2 text-right tabular-nums">{{ p.jersey_number ?? "" }}</td>
							<td class="px-3 py-2">{{ p.jersey_size || "" }}</td>
						</tr>
					</tbody>
				</table>
			</div>

			<div v-if="!loading && players.length" class="mt-3 flex items-center justify-between">
				<div class="flex gap-1">
					<Button
						v-for="size in pageSizes"
						:key="size"
						:label="String(size)"
						:variant="size === pageLength ? 'solid' : 'subtle'"
						@click="setPageLength(size)"
					/>
				</div>
				<Button
					v-if="players.length < total"
					:label="__('Load More')"
					:loading="loadingMore"
					@click="loadMore"
				/>
			</div>
		</div>
	</div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { Badge, Button } from "frappe-ui";
import excelIcon from "lucide-static/icons/file-spreadsheet.svg?raw";

const collegeField = ref(null);
const playerField = ref(null);
const eidStatusField = ref(null);
const validityDateField = ref(null);
const college = ref("");
const player = ref("");
const eidStatus = ref("");
const validityDate = ref(frappe.datetime.get_today());
const players = ref([]);
const total = ref(0);
const loading = ref(false);
const loadingMore = ref(false);

const pageSizes = [30, 60, 100];
const pageLength = ref(pageSizes[0]);

const statusTheme = { Valid: "green", Expired: "red", Missing: "amber" };
const columns = [
	{ label: "#" },
	{ label: "Player Name" },
	{ label: "College Code" },
	{ label: "College" },
	{ label: "Pass Year" },
	{ label: "EID" },
	{ label: "EID Expiry" },
	{ label: "EID Status" },
	{ label: "Jersey No.", class: "text-right" },
	{ label: "Jersey Size" },
];

function filterArgs() {
	return {
		college: college.value || null,
		player: player.value || null,
		eid_status: eidStatus.value || null,
		validity_date: validityDate.value,
	};
}

async function fetchPage(start) {
	const r = await frappe.call({
		method: "cricket_league.api.get_player_report",
		args: { ...filterArgs(), start, page_length: pageLength.value },
	});
	total.value = r.message.total;
	return r.message.data;
}

async function load() {
	loading.value = true;
	try {
		players.value = await fetchPage(0);
	} finally {
		loading.value = false;
	}
}

async function loadMore() {
	loadingMore.value = true;
	try {
		players.value = players.value.concat(await fetchPage(players.value.length));
	} finally {
		loadingMore.value = false;
	}
}

function setPageLength(size) {
	if (size === pageLength.value) return;
	pageLength.value = size;
	load();
}

function downloadExcel() {
	const query = new URLSearchParams();
	for (const [key, value] of Object.entries(filterArgs())) {
		if (value) query.append(key, value);
	}
	window.open(`/api/method/cricket_league.api.download_player_report?${query}`);
}

function formatDate(d) {
	return d ? frappe.datetime.str_to_user(d) : "";
}

onMounted(() => {
	// Reuse Frappe's Link control so the filter gets standard college autocomplete
	const collegeControl = frappe.ui.form.make_control({
		parent: collegeField.value,
		df: {
			fieldtype: "Link",
			options: "College",
			fieldname: "college",
			placeholder: __("Filter by College"),
			change() {
				const value = collegeControl.get_value() || "";
				if (value !== college.value) {
					college.value = value;
					// A picked player may not belong to the new college
					if (player.value) {
						player.value = "";
						playerControl.set_value("");
					}
					load();
				}
			},
		},
		render_input: true,
	});

	const playerControl = frappe.ui.form.make_control({
		parent: playerField.value,
		df: {
			fieldtype: "Link",
			options: "Player",
			fieldname: "player",
			placeholder: __("Filter by Player"),
			get_query() {
				const filters = { disabled: 0 };
				if (college.value) filters.college = college.value;
				return { filters };
			},
			change() {
				const value = playerControl.get_value() || "";
				if (value !== player.value) {
					player.value = value;
					load();
				}
			},
		},
		render_input: true,
	});

	const eidStatusControl = frappe.ui.form.make_control({
		parent: eidStatusField.value,
		df: {
			fieldtype: "Select",
			fieldname: "eid_status",
			placeholder: __("EID Status"),
			options: [
				{ label: __("All EID Status"), value: "" },
				{ label: __("Valid"), value: "Valid" },
				{ label: __("Expired"), value: "Expired" },
				{ label: __("Missing"), value: "Missing" },
				{ label: __("Not Valid (Expired or Missing)"), value: "Not Valid" },
			],
			change() {
				const value = eidStatusControl.get_value() || "";
				if (value !== eidStatus.value) {
					eidStatus.value = value;
					load();
				}
			},
		},
		render_input: true,
	});

	const validityDateControl = frappe.ui.form.make_control({
		parent: validityDateField.value,
		df: {
			fieldtype: "Date",
			fieldname: "validity_date",
			placeholder: __("Validity Date"),
			reqd: 1,
			change() {
				const value = validityDateControl.get_value();
				// Mandatory: fall back to today instead of loading without a date
				if (!value) {
					frappe.show_alert({ message: __("Validity Date is mandatory"), indicator: "orange" });
					validityDateControl.set_value(frappe.datetime.get_today());
					return;
				}
				if (value !== validityDate.value) {
					validityDate.value = value;
					load();
				}
			},
		},
		render_input: true,
	});
	validityDateControl.set_value(validityDate.value);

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
.report-filter {
	width: 220px;
}
.report-filter :deep(.frappe-control) {
	margin-bottom: 0;
}
.report-actions {
	display: flex;
	align-items: center;
	gap: 16px;
	margin-left: auto;
}
</style>
