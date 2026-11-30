from __future__ import annotations

import sys
import unittest
from pathlib import Path

INSTALL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(INSTALL_DIR / "lib"))

from tekne_profiles import load_profiles, shell_init  # noqa: E402


class InstallProfilesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = load_profiles()

    def test_package_lists_have_no_duplicates(self) -> None:
        package_lists = {
            "global.pacstrap_base_packages": self.data["global"]["pacstrap_base_packages"],
        }
        for hostname, profile in self.data["hosts"].items():
            package_lists[f"{hostname}.mcode_packages"] = profile["mcode_packages"]

        for name, packages in package_lists.items():
            with self.subTest(name=name):
                self.assertEqual(len(packages), len(set(packages)))

    def test_profiles_define_installer_policy(self) -> None:
        for hostname, profile in self.data["hosts"].items():
            with self.subTest(hostname=hostname):
                self.assertTrue(profile["chroot_ansible_tags"])
                self.assertIn("user", profile["chroot_ansible_tags"])
                self.assertTrue(profile["post_install_command"])
                self.assertNotIn("sudo ", profile["post_install_command"])
                self.assertTrue(profile["maintenance_playbook"])
                self.assertTrue(profile["maintenance_inventory"])
                self.assertTrue(profile["maintenance_tags"])
                profile_path = (
                    INSTALL_DIR.parent
                    / "inventories"
                    / "personal"
                    / "host_vars"
                    / f"{hostname}.yml"
                )
                self.assertTrue(profile_path.is_file())

    def test_workstation_chroot_writes_ssh_config_from_vault(self) -> None:
        # Workstations reach HashiCorp Vault on THEMIS during the live-ISO
        # chroot. THEMIS itself cannot: Vault is not running yet in chroot.
        for hostname in ("ASTER", "YUGEN", "KVM"):
            with self.subTest(hostname=hostname):
                tags = self.data["hosts"][hostname]["chroot_ansible_tags"]
                self.assertIn("ssh_config", tags)
                self.assertLess(tags.index("user"), tags.index("ssh_config"))
        self.assertNotIn("ssh_config", self.data["hosts"]["THEMIS"]["chroot_ansible_tags"])

    def test_host_packages_do_not_repeat_base_packages(self) -> None:
        base = set(self.data["global"]["pacstrap_base_packages"])
        for hostname, profile in self.data["hosts"].items():
            with self.subTest(hostname=hostname):
                self.assertFalse(base.intersection(profile["mcode_packages"]))

    def test_shell_init_exports_profile_policy(self) -> None:
        output = shell_init(self.data)
        self.assertIn("HOST_CHROOT_ANSIBLE_TAGS", output)
        self.assertIn("HOST_POST_INSTALL_COMMAND", output)
        self.assertIn("HOST_DISK1_START_MIB", output)
        self.assertIn("HOST_DISK1_MOUNT", output)
        self.assertIn("[ASTER]=1", output)
        self.assertIn("[YUGEN]=/home/dvaliente/Games", output)
        self.assertIn("HOST_ROOT_FSTYPE", output)
        self.assertIn("HOST_DISK1_FSTYPE", output)
        self.assertIn("HOST_DISK2_FSTYPE", output)
        self.assertIn("[ASTER]=ext4", output)
        self.assertIn("[ASTER]=xfs", output)
        self.assertIn("[YUGEN]=ext4", output)
        self.assertIn("[THEMIS]=f2fs", output)
        self.assertIn("[YUGEN]=xfs", output)
        self.assertIn("declare -gr GPT_TAIL_RESERVE_MIB=4", output)
        self.assertIn("declare -gA HOST_DISK0_LBAF=(\n)", output)
        self.assertNotIn("[YUGEN]", output.split("HOST_DISK0_LBAF=", 1)[1].split("declare ", 1)[0])
        self.assertIn("declare -gA HOST_DISK1_LBAF=(\n  [YUGEN]=1\n)", output)
        self.assertIn("declare -gA HOST_DISK2_LBAF=(\n  [YUGEN]=1\n)", output)
        self.assertIn("declare -gA HOST_DISK1_START_MIB=(\n  [ASTER]=1\n  [KVM]=1\n  [THEMIS]=0\n  [YUGEN]=1\n)", output)

    def test_yugen_install_policy(self) -> None:
        yugen = self.data["hosts"]["YUGEN"]
        self.assertIn("nvme_core.default_ps_max_latency_us=0", yugen["kernel_cmdline"])
        self.assertIn("mitigations=off", yugen["kernel_cmdline"])
        self.assertNotIn("onedrive", yugen["maintenance_tags"])
        self.assertNotIn("onedrive", self.data["hosts"]["ASTER"]["maintenance_tags"])
        self.assertNotIn("intel-ucode", self.data["global"]["pacstrap_base_packages"])
        for profile in self.data["hosts"].values():
            self.assertNotIn("kernel.split_lock_mitigate", profile["kernel_cmdline"])
            self.assertNotIn("custom_repositories", profile)
            self.assertNotIn("additional_repositories", profile)
            self.assertNotIn("services", profile)

    def test_lbaf_stays_unset_until_a_profile_opts_in(self) -> None:
        data = load_profiles()
        data["hosts"]["ASTER"]["disk0_lbaf"] = 1
        data["hosts"]["ASTER"]["disk1_lbaf"] = 0
        output = shell_init(data)
        self.assertIn("declare -gA HOST_DISK0_LBAF=(\n  [ASTER]=1\n)", output)
        self.assertIn("declare -gA HOST_DISK1_LBAF=(\n  [ASTER]=0\n  [YUGEN]=1\n)", output)

    def test_lbaf_and_tail_reserve_reject_invalid_values(self) -> None:
        data = load_profiles()
        data["hosts"]["ASTER"]["disk0_lbaf"] = -1
        with self.assertRaises(ValueError):
            shell_init(data)
        data = load_profiles()
        data["global"]["gpt_tail_reserve_mib"] = True
        with self.assertRaises(ValueError):
            shell_init(data)


if __name__ == "__main__":
    unittest.main()
