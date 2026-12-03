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
"""Module for CI service base classes."""
from dataclasses           import make_dataclass
from datetime              import datetime
from os                    import environ
from typing                import Optional as Nullable

from pyTooling.Decorators  import export
from pyTooling.MetaClasses import abstractmethod

from pyVersioning          import VersioningException, GitHelperMixin, SelfDescriptive, GitShowCommand, BaseService, \
                                  Platform


@export
class ServiceError(VersioningException):
	"""Exception raised when a CI service's environment variable is missing or can't be parsed."""


@export
class CIService(BaseService, GitHelperMixin):
	"""Base-class to collect Git and other platform and environment information from CI service environment variables."""

	ENV_INCLUDE_FILTER: tuple[str, ...] = ()  #: Prefixes of environment variable names collected by :meth:`GetEnvironment`.
	ENV_EXCLUDE_FILTER: tuple[str, ...] = ()  #: Suffixes of environment variable names skipped by :meth:`GetEnvironment`.
	ENV_INCLUDES: tuple[str, ...] =       ()  #: Names of environment variables collected in addition.
	ENV_EXCLUDES: tuple[str, ...] =       ()  #: Names of environment variables removed from the collection.

	def GetEnvironment(self) -> dict[str, str]:
		"""
		Return the CI service's environment variables.

		Selected are the variables whose names start with a prefix of :data:`ENV_INCLUDE_FILTER` and don't end with a
		suffix of :data:`ENV_EXCLUDE_FILTER`, plus the variables named in :data:`ENV_INCLUDES`, minus those named in
		:data:`ENV_EXCLUDES`.

		:returns: Variable names and their values.
		"""

		filteredEnv = {key: value for (key, value) in environ.items() if key.startswith(self.ENV_INCLUDE_FILTER) and not key.endswith(self.ENV_EXCLUDE_FILTER)}  # pylint: disable=line-too-long

		# manually add some variables
		for key in self.ENV_INCLUDES:
			try:
				filteredEnv[key] = environ[key]
			except KeyError:
				pass

		# manually delete some variables
		for key in self.ENV_EXCLUDES:
			try:
				del filteredEnv[key]
			except KeyError:
				pass

		def func(s):
			for e in filteredEnv.keys():
				yield e, s.__getattribute__(e)

		Environment = make_dataclass(
			"Environment",
			[(name, str) for name in filteredEnv.keys()],
			# bases=(SelfDescriptive,),
			namespace={
				'as_dict':       lambda self: filteredEnv,
				'Keys':          lambda self: filteredEnv.keys(),
				'KeyValuePairs': lambda self: func(self)
			},
			# slots=True,
			repr=True
		)

		return Environment(**filteredEnv)

	@abstractmethod
	def GetGitHash(self) -> str:  # type: ignore[empty-body]
		"""
		Returns the Git hash (SHA1 - 160-bit) as a string.

		:returns: Git hash as a hex formated string (40 characters).
		"""

	# @abstractmethod
	def GetCommitDate(self) -> datetime:
		"""
		Returns the commit date as a :class:`~datetime.datetime`.

		:returns: Git commit date as :class:`~datetime.datetime`.
		"""
		datetimeString = self.ExecuteGitShow(GitShowCommand.CommitDateTime, self.GetGitHash())
		return datetime.fromtimestamp(int(datetimeString))

	@abstractmethod
	def GetGitBranch(self) -> Nullable[str]:  # type: ignore[empty-body]
		"""
		Returns Git branch name or ``None``, if not checked out on a branch.

		:returns: Git branch name or ``None``.
		"""

	@abstractmethod
	def GetGitTag(self) -> Nullable[str]:  # type: ignore[empty-body]
		"""
		Returns Git tag name or ``None``, if not checked out on a branch.

		:returns: Git tag name or ``None``.
		"""

	@abstractmethod
	def GetGitRepository(self) -> str:  # type: ignore[empty-body]
		"""
		Returns the Git repository URL.

		:returns: Git repository URL.
		"""


@export
class WorkStation(BaseService):
	def GetPlatform(self) -> Platform:
		return Platform("NO-CI")
