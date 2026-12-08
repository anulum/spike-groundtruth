# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SPIKE-GROUNDTRUTH — native source and licence provenance

"""Verify maintained source notices, exact JSON sidecars and licensed assets."""

import hashlib
from pathlib import Path

from groundtruth_validation.inputs import read_file, read_json
from groundtruth_validation.report import Finding, Refusal, Report
from groundtruth_validation.structure import maintained_paths

NOTICE_LINES = (
    "SPDX-License-" + "Identifier: AGPL-3.0-or-later",
    "Commercial license available",
    "© Concepts 1996–2026 Miroslav Šotek. All rights reserved.",
    "© Code 2020–2026 Miroslav Šotek. All rights reserved.",
    "ORCID: 0009-0009-3560-0851",
    "Contact: www.anulum.li | protoscience@anulum.li",
)
COPYRIGHT_LINES = (
    "SPDX-FileCopyrightText: 1996-2026 Miroslav Šotek <protoscience@anulum.li> (concepts)",
    "SPDX-FileCopyrightText: 2020-2026 Miroslav Šotek <protoscience@anulum.li> (code)",
)
ASSET_SHA256 = {
    "docs/assets/anulum_logo_company.jpg": "d98a731a2b4b3b8880979d2e2f2c5cb722cc45d3f75b988e81c301902c7d1143",
    "docs/assets/anulum_logo.png": "fe4b3b24226e87045d4aac09284f30ee8a83bd95f9af0509272a063e284067d3",
    "docs/assets/fortis_studio_logo.jpg": "844c5d764c8ad0a030e8f7b83c7e878bb4ebec42ea6e40223f65f344769568c0",
    "LICENSES/LicenseRef-Owner-Supplied-Emblem.txt": "8b48186fbe7642ede80da256e7e52ee07470835921d27084035c1d7bf609b85e",
    "docs/assets/brand/PROTOSCIENCE.svg": "4e9ce3e8daad06abfd40adaacf6cc1eb0fb9d5de54ce870f6811716f6cba4763",
    "docs/assets/brand/PROTOSCIENCE_transparent.png": "b7bc0567e7a7535f2fd0f8ee9f929e4616ee957c52dba8331dda65d5ba1f35be",
    "docs/assets/brand/SC-NCS_emblem_black.svg": "c48710c41eb3fd6fb08349c24a24676edd172063aab7076d8f10c8bbd054c2cc",
    "docs/assets/brand/SC-NCS_emblem_black_2048.png": "627774b8ab9e47f84de286286577d817ee4354e6be67250402090eb5b09b6512",
    "docs/assets/brand/SC-NCS_emblem_white.svg": "2d27586071c1d5047c043f19a30382fbb321f02fd139633dd148e6ae88ea6c5b",
    "docs/assets/brand/SC-NCS_emblem_white_2048.png": "aba72ca1606cd900541123a14723a39e97202b7765eea926fa3d25fee597b421",
    "docs/assets/brand/SC-NCS_logo_with_title_black.svg": "d09b6ddb592d9462c6fdaf67635b913169d75c8fe6c29fd930ea481bf1414649",
    "docs/assets/brand/SC-NCS_logo_with_title_black_2048.png": "bf394e4388d18c593be3731ca08986f92a2a652bcb413ba26dfde2f25f30faee",
    "docs/assets/brand/SC-NCS_logo_with_title_white.svg": "2a99fdebd4631f83e995414e29feddf5e5c16321fd69ae68af7b365c74ad7754",
    "docs/assets/brand/SC-NCS_logo_with_title_white_2048.png": "3f9e2a2ebb528d8a758d683a671bb405bd44922ed9a166b590cf8e9c0d3bf258",
    "docs/assets/brand/anulum_aaa.svg": "350b0de8ade43bc49fcc36a3970f9fc6bbcc0e4f263f379d660f88e31cb30115",
    "docs/assets/brand/anulum_aaa_transparent.png": "1dee2ee324e2ba21db5da40279aebb830e18fb46f9eea944148b841e601ee599",
    "docs/assets/protoscience_logo.png": "7a02583f529c36fe7c0ea6f198eb1c1649d6a06437fde402e79493ae15dd3b0a",
    "docs/assets/sc_neurocore_board_protection_records.svg": "1f59bf092dc2ab0da6728d06599f5328e91f63425c3935ff62ce13deba946c54",
    "docs/assets/sc_neurocore_capability_proof_matrix.svg": "cca61c36600f7325ae9cd5231a93c662616b96b29fadb1765c502b3463625ca3",
    "docs/assets/sc_neurocore_circuit_platform_map.svg": "883b5295131b8a12c2645bf8daf01eabc67956e8d5e59842860a4aab3b4cbe77",
    "docs/assets/sc_neurocore_delivery_status_2026.svg": "e91a63fdd1feb2aa2043dfec5207749dd90f53415d71b6a1ae58fd4b58394ea5",
    "docs/assets/sc_neurocore_design_lifecycle.svg": "2d381466d3e98014ee9496fdfd5157b0396d8a14f594af74ecc9d97d783f1790",
    "docs/assets/sc_neurocore_group_map.svg": "d6e969f3ee7900e9590afaa1bec76f2900d57fe4d8acd105111a1e6993c9e108",
    "docs/assets/sc_neurocore_moats_pipeline.svg": "09b562c4f20712f2d31fd35f89760fccfa53560e7d998fa8acfe4256abd4a7c1",
    "docs/assets/sc_neurocore_partner_entry_map.svg": "43eb9593a813d227df508b64c76a299d00f630f80590bfdcc9deea4e91b8e809",
    "docs/assets/sc_neurocore_process_map.svg": "f37378eb71267b0b0b138cc0ac4b78cfc8d1b099f0e03f4a09173f31c1bb983b",
    "docs/assets/sc_neurocore_programme_trajectory.svg": "481f95f4ea67e6976dafbc90a4f08f6417e3335371c566f96fb3dccf6f719074",
    "docs/assets/sc_neurocore_repository_standard.svg": "0c84e50d7bd0fbd7270e1263a6b7a27f7eed698aa29e3f66040011ff2c4c8964",
    "docs/assets/sc_neurocore_roadmap_layers_gates.svg": "557cafec3c7ce0726538b567eaac97e309958725bd6ddbcff2d6f08e76a98cc2",
    "docs/assets/sc_neurocore_studio_evidence.svg": "911bcebe2078f1499f52681f3f1a1cbe1dbb3053c13783a2f9a07fe2edaa727b",
    "docs/assets/sc_neurocore_studio_first_experiment.svg": "f88d96c0cf1138b0e93f2cf12c5b66526f6b29cedda1d51bf01ee36d71d0200d",
    "docs/assets/sc_neurocore_studio_workflow.svg": "2d42c0b3415d6a14fe004f64b07b16df9b0897010b8bd36c3e5202ff89e73b56",
    "docs/assets/sc_neurocore_target_state.svg": "2d1891201c8864152e42e9723120c6e709e588d9ef4f47d2e8d92cbd9774b2d0",
    "docs/assets/spike-groundtruth_header.png": "407741dd599e05cc13e1947b98bf43340edca1a428664a7b79aa245bbcc38b61",
}
LICENCE_SHA256 = "d8a6cc31abc16b6748c7a21f21611f5a1ec33f67d22ca23d7da1c19b95496bee"


def validate_notice(text: str, *, markdown: bool = False, sidecar: bool = False) -> bool:
    """Check the exact native notice shape and project ownership line.

    Parameters
    ----------
    text : str
        Decoded source bytes.
    markdown : bool
        Require an invisible HTML comment around the seven records.
    sidecar : bool
        Require unprefixed records and exact additional copyright records.

    Returns
    -------
    bool
        Whether the source has the complete applicable native notice.
    """
    lines = text.splitlines()
    if markdown:
        if not lines or lines[0] != "<!--" or len(lines) < 9 or lines[8] != "-->":
            return False
        records = lines[1:8]
    elif sidecar:
        if len(lines) != 9 or tuple(lines[7:]) != COPYRIGHT_LINES:
            return False
        records = lines[:7]
    else:
        if any(not line.startswith("# ") for line in lines[:7]):
            return False
        records = [line.removeprefix("# ") for line in lines[:7]]
    return (
        len(records) == 7
        and tuple(records[:6]) == NOTICE_LINES
        and records[6].startswith("SPIKE-GROUNDTRUTH — ")
        and len(records[6]) > len("SPIKE-GROUNDTRUTH — ")
    )


def validate_provenance(root: Path) -> Report:
    """Validate every actual maintained file's ownership or exact licensed bytes.

    Parameters
    ----------
    root : Path
        Standalone repository with a real Git-maintained source inventory.

    Returns
    -------
    Report
        Located provenance findings; absence and unreadability never pass.
    """
    report = Report("source_provenance", [])
    try:
        paths = maintained_paths(root)
    except Refusal as exc:
        report.findings.append(exc.finding)
        return report
    if not paths:
        report.findings.append(Finding("source.empty", ".", "No maintained source is available."))
    for relative in paths:
        try:
            if relative in ASSET_SHA256:
                raw = read_file(root, relative, limit=2_097_152)
                if hashlib.sha256(raw).hexdigest() != ASSET_SHA256[relative]:
                    report.findings.append(
                        Finding(
                            "asset.identity",
                            relative,
                            "Branding asset differs from licensed source.",
                        )
                    )
                continue
            if relative in ("LICENSE", "LICENSES/AGPL-3.0-or-later.txt"):
                if hashlib.sha256(read_file(root, relative)).hexdigest() != LICENCE_SHA256:
                    report.findings.append(
                        Finding(
                            "licence.identity",
                            relative,
                            "Standard licence text differs from the preserved original.",
                        )
                    )
                continue
            if relative.endswith(".json"):
                read_json(root, relative)
                sidecar = relative + ".license"
                if not validate_notice(read_file(root, sidecar).decode("utf-8"), sidecar=True):
                    report.findings.append(
                        Finding(
                            "json.sidecar",
                            relative,
                            "JSON needs its exact regular ownership sidecar.",
                        )
                    )
                continue
            text = read_file(root, relative).decode("utf-8", errors="strict")
            if not validate_notice(
                text, markdown=relative.endswith(".md"), sidecar=relative.endswith(".license")
            ):
                report.findings.append(
                    Finding(
                        "source.notice",
                        relative,
                        "Source notice is missing, conflicting or incorrect.",
                    )
                )
        except Refusal as exc:
            report.findings.append(exc.finding)
        except UnicodeError:
            report.findings.append(
                Finding("source.encoding", relative, "Unrecognised binary or invalid UTF-8 source.")
            )
    return report
