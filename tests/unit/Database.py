# ==================================================================================================================== #
#            __     __            _             _                                                                      #
#  _ __  _   \ \   / /__ _ __ ___(_) ___  _ __ (_)_ __   __ _                                                          #
# | '_ \| | | \ \ / / _ \ '__/ __| |/ _ \| '_ \| | '_ \ / _` |                                                         #
# | |_) | |_| |\ V /  __/ |  \__ \ | (_) | | | | | | | | (_| |                                                         #
# | .__/ \__, | \_/ \___|_|  |___/_|\___/|_| |_|_|_| |_|\__, |                                                         #
# |_|    |___/                                          |___/                                                          #
# ==================================================================================================================== #
# Authors:                                                                                                             #
#   Patrick Lehmann                                                                                                    #
#                                                                                                                      #
# License:                                                                                                             #
# ==================================================================================================================== #
# Copyright 2020-2026 Patrick Lehmann - Boetzingen, Germany                                                            #
#                                                                                                                      #
# Licensed under the Apache License, Version 2.0 (the "License");                                                      #
# you may not use this file except in compliance with the License.                                                     #
# You may obtain a copy of the License at                                                                              #
#                                                                                                                      #
#   http://www.apache.org/licenses/LICENSE-2.0                                                                         #
#                                                                                                                      #
# Unless required by applicable law or agreed to in writing, software                                                  #
# distributed under the License is distributed on an "AS IS" BASIS,                                                    #
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.                                             #
# See the License for the specific language governing permissions and                                                  #
# limitations under the License.                                                                                       #
#                                                                                                                      #
# SPDX-License-Identifier: Apache-2.0                                                                                  #
# ==================================================================================================================== #
#
"""Unit tests for project information."""
from pyTooling.Versioning import SemanticVersion
from pyTooling.Testing    import Testcase

from pyVersioning         import Project as pyV_Project, Compiler as pyV_Compiler


if __name__ == "__main__":
	print("ERROR: you called a testcase declaration file as an executable module.")
	print("Use: 'python -m unittest <testcase module>'")
	exit(1)


class Project(Testcase):
	def test_ProjectName(self) -> None:
		name = "Project 1"
		variant = ""

		project = pyV_Project(name)

		self.assertEqual(project.name, name)
		self.assertEqual(project.variant, variant)
		self.assertEqual(project.version, SemanticVersion.Parse("0.0.0"))

	def test_ProjectName_VariantName(self) -> None:
		name = "Project 1"
		variant = "Variant 1"

		project = pyV_Project(name, variant=variant)

		self.assertEqual(project.name, name)
		self.assertEqual(project.variant, variant)
		self.assertEqual(project.version, SemanticVersion.Parse("0.0.0"))

	def test_ProjectName_VersionAsString(self) -> None:
		name = "Project 1"
		variant = ""
		version = "0.1.2"

		project = pyV_Project(name, version)

		self.assertEqual(project.name, name)
		self.assertEqual(project.variant, variant)
		self.assertEqual(project.version, SemanticVersion.Parse(version))

	def test_ProjectName_VersionAsVersion(self) -> None:
		name = "Project 1"
		variant = ""
		version = SemanticVersion.Parse("1.3.2")

		project = pyV_Project(name, version)

		self.assertEqual(project.name, name)
		self.assertEqual(project.variant, variant)
		self.assertIs(project.version, version)


class Compiler(Testcase):
	def test_CompilerName(self) -> None:
		name = "GCC"

		compiler = pyV_Compiler(name)

		self.assertEqual(compiler.name, name)
		self.assertEqual(compiler.version, SemanticVersion.Parse("0.0.0"))
		self.assertEqual(compiler.configuration, "")
		self.assertEqual(compiler.options, "")

	def test_CompilerName_VersionAsString(self) -> None:
		name = "GCC"
		version = "14.2.0"

		compiler = pyV_Compiler(name, version)

		self.assertEqual(compiler.name, name)
		self.assertEqual(compiler.version, SemanticVersion.Parse(version))

	def test_CompilerName_VersionAsVersion(self) -> None:
		name = "GCC"
		version = SemanticVersion.Parse("14.2.0")

		compiler = pyV_Compiler(name, version)

		self.assertEqual(compiler.name, name)
		self.assertIs(compiler.version, version)
