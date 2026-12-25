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
__author__ =            "Patrick Lehmann"
__email__ =             "Paebbels@gmail.com"
__copyright__ =         "2020-2026, Patrick Lehmann"
__license__ =           "Apache License, Version 2.0"
__version__ =           "0.19.0"
__keywords__ =          ["Python3", "Template", "Versioning", "Git"]
__project_url__ =       "https://GitHub.com/Paebbels/pyVersioning"
__documentation_url__ = "https://Paebbels.github.io/pyVersioning"
__issue_tracker_url__ = "https://GitHub.com/Paebbels/pyVersioning/issues"

from dataclasses                import make_dataclass
from datetime                   import date, time, datetime
from enum                       import Enum, auto
from os                         import environ
from subprocess                 import run as subprocess_run, PIPE, CalledProcessError
from typing                     import Union, Any, ClassVar, Generator, Optional as Nullable

from pyTooling.Common           import getTypeName
from pyTooling.Decorators       import export, readonly
from pyTooling.MetaClasses      import ExtendedType
from pyTooling.Versioning       import SemanticVersion
from pyTooling.TerminalUI       import ILineTerminal

from pyVersioning.Configuration import Configuration, Project, Compiler, Build


@export
class VersioningException(Exception):
	"""Base-exception for all exceptions thrown by pyVersioning."""

	@readonly
	def HasNotes(self) -> bool:
		"""
		Read-only property to return if the warning has attached notes.

		:returns: True, if the warning has attached notes.
		"""
		return hasattr(self, "__notes__") and self.__notes__ is not None and len(self.__notes__) > 0

	@readonly
	def Notes(self) -> tuple[str, ...]:
		"""
		Read-only property to return the warning's attached notes.

		:returns: Attached notes.
		"""
		return tuple(self.__notes__) if hasattr(self, "__notes__") else tuple()


@export
class ToolError(VersioningException):
	"""Exception thrown when a data collection tools has an error."""

	command:      str    #: Command that caused the exception.
	errorMessage: str    #: Error message returned by the tool.

	def __init__(self, command: str, errorMessage: str) -> None:
		"""

		:param command:      Command that caused the exception.
		:param errorMessage: Error message returned by the tool.
		"""
		super().__init__(errorMessage)
		self.command = command
		self.errorMessage = errorMessage


@export
class SelfDescriptive(metaclass=ExtendedType, slots=True, mixin=True):
	# TODO: could this be filled with a decorator?
	_PUBLIC: ClassVar[tuple[str, ...]]  #: Names of the public properties, listed by :meth:`Keys`.

	def Keys(self) -> Generator[str, None, None]:
		for element in self._PUBLIC:
			yield element

	def KeyValuePairs(self) -> Generator[tuple[str, Any], None, None]:
		for element in self._PUBLIC:
			value = self.__getattribute__(element)
			yield element, value


@export
class Tool(SelfDescriptive):
	"""This data structure class describes the tool name and version of pyVersioning."""

	_name:    str              #: Name of pyVersioning
	_version: SemanticVersion  #: Version of the pyVersioning

	_PUBLIC:  ClassVar[tuple[str, ...]] = ("name", "version")  #: Names of the public properties.

	def __init__(self, name: str, version: SemanticVersion) -> None:
		"""
		Initialize a tool with name and version.

		:param name:    The tool's name.
		:param version: The tool's version.
		"""
		self._name = name
		self._version = version

	@readonly
	def name(self) -> str:
		"""
		Read-only property to access the name of the tool (:attr:`_name`).

		:returns: Name of the tool.
		"""
		return self._name

	@readonly
	def version(self) -> SemanticVersion:
		"""
		Read-only property to access the version of the tool (:attr:`_version`).

		:returns: Version of the tool as :class:`SemanticVersion`.
		"""
		return self._version

	def __str__(self) -> str:
		"""
		Return a string representation of this tool description.

		:returns: The tool's name and version.
		"""
		return f"{self._name} - {self._version}"


@export
class Date(date, SelfDescriptive):
	"""
	This data structure class describes a date (dd.mm.yyyy).
	"""

	_PUBLIC: ClassVar[tuple[str, ...]] = ("day", "month", "year")  #: Names of the public properties.


@export
class Time(time, SelfDescriptive):
	"""
	This data structure class describes a time (hh:mm:ss).
	"""

	_PUBLIC: ClassVar[tuple[str, ...]] = ("hour", "minute", "second")  #: Names of the public properties.


@export
class Person(SelfDescriptive):
	"""
	This data structure class describes a person with name and email address.

	This class is used to describe an author or committer in a version control system.
	"""

	_name:  str    #: Name of the person.
	_email: str    #: Email address of the person.

	_PUBLIC: ClassVar[tuple[str, ...]] = ("name", "email")  #: Names of the public properties.

	def __init__(self, name: str, email: str) -> None:
		"""
		Initialize a person with name and email address.

		:param name:  The person's name.
		:param email: The person's email address.
		"""
		self._name = name
		self._email = email

	@readonly
	def name(self) -> str:
		"""
		Read-only property to access the name of the person (:attr:`_name`).

		:returns: Name of the person.
		"""
		return self._name

	@readonly
	def email(self) -> str:
		"""
		Read-only property to access the email address of the person (:attr:`_email`).

		:returns: Email address of the person.
		"""
		return self._email

	def __str__(self) -> str:
		"""
		Return a string representation of a person (committer, author, ...).

		:returns: The persons name and email address.
		"""
		return f"{self._name} <{self._email}>"


@export
class Commit(SelfDescriptive):
	"""
	This data structure class describes a Git commit with Hash, commit date and time, committer, author and commit
	description.
	"""

	_hash:      str                        #: Hash of the commit.
	_date:      date                       #: Date of the commit.
	_time:      time                       #: Time of the commit.
	_author:    Person                     #: Author of the commit.
	_committer: Person                     #: Committer of the commit.
	_comment:   str                        #: Commit message.
	_oneline:   Union[str,  bool] = False  #: First line of the commit message.

	_PUBLIC: ClassVar[tuple[str, ...]] = ("hash", "date", "time", "author", "committer", "comment", "oneline")  #: Names of the public properties.

	def __init__(self, hash: str, date: date, time: time, author: Person, committer: Person, comment: str) -> None:
		"""
		Initialize a Git commit.

		:param hash:      The commit's hash.
		:param date:      The commit's date.
		:param time:      The commit's time.
		:param author:    The commit's author.
		:param committer: The commit's committer.
		:param comment:   The commit's comment.
		"""
		self._hash = hash
		self._date = date
		self._time = time
		self._author = author
		self._committer = committer
		self._comment = comment

		if comment != "":
			self._oneline = comment.split("\n")[0]

	@readonly
	def hash(self) -> str:
		"""
		Read-only property to access the hash of the commit (:attr:`_hash`).

		:returns: Hash of the commit as string.
		"""
		return self._hash

	@readonly
	def date(self) -> date:
		"""
		Read-only property to access the date of the commit (:attr:`_date`).

		:returns: Date of the commit as :class:`date`.
		"""
		return self._date

	@readonly
	def time(self) -> time:
		"""
		Read-only property to access the time of the commit (:attr:`_time`).

		:returns: Time of the commit as :class:`time`.
		"""
		return self._time

	@readonly
	def author(self) -> Person:
		"""
		Read-only property to access the author of the commit (:attr:`_author`).

		:returns: Author of the commit as :class:`Person`.
		"""
		return self._author

	@readonly
	def committer(self) -> Person:
		"""
		Read-only property to access the committer of the commit (:attr:`_committer`).

		:returns: Committer of the commit as :class:`Person`.
		"""
		return self._committer

	@readonly
	def comment(self) -> str:
		"""
		Read-only property to access the comment of the commit (:attr:`_comment`).

		:returns: Author of the comment as string.
		"""
		return self._comment

	@readonly
	def oneline(self) -> Union[str,  bool]:
		"""
		Read-only property to access the one-line description of the commit (:attr:`_oneline`).

		:returns: First line of the commit message.
		"""
		return self._oneline

	def __str__(self) -> str:
		"""
		Return a string representation of a commit.

		:returns: The date, time, committer, hash and one-liner description.
		"""
		return f"{self._date} {self._time} - {self._committer} - {self._hash} - {self._oneline}"


@export
class Git(SelfDescriptive):
	"""
	This data structure class describes all collected data from Git.
	"""
	_commit:     Commit  #: Git commit information
	_reference:  str     #: Git reference (branch or tag)
	_tag:        str     #: Git tag
	_branch:     str     #: Git branch
	_repository: str     #: Git repository URL

	_PUBLIC: ClassVar[tuple[str, ...]] = ("commit", "reference", "tag", "branch", "repository")  #: Names of the public properties.

	def __init__(self, commit: Commit, repository: str, tag: str = "", branch: str = "") -> None:
		self._commit = commit
		self._tag = tag
		self._branch = branch
		self._repository = repository

		if tag != "":
			self._reference = tag
		elif branch != "":
			self._reference = branch
		else:
			self._reference = "[Detached HEAD]"

	@readonly
	def commit(self) -> Commit:
		"""
		Read-only property to access the Git commit (:attr:`_commit`).

		:returns: The commit information as :class:`Commit`.
		"""
		return self._commit

	@readonly
	def reference(self) -> str:
		"""
		Read-only property to access the Git reference (:attr:`_reference`).

		A reference is either a branch or tag.

		:returns: The current Git reference as string.
		"""
		return self._reference

	@readonly
	def tag(self) -> str:
		"""
		Read-only property to access the Git tag (:attr:`_tag`).

		:returns: The current Git tag name as string.
		"""
		return self._tag

	@readonly
	def branch(self) -> str:
		"""
		Read-only property to access the Git branch (:attr:`_branch`).

		:returns: The current Git branch name as string.
		"""
		return self._branch

	@readonly
	def repository(self) -> str:
		"""
		Read-only property to access the Git repository URL (:attr:`_repository`).

		:returns: The current Git repository URL as string.
		"""
		return self._repository

	def __str__(self) -> str:
		"""
		Return a string representation of a repository.

		:returns: The date, time, committer, hash and one-liner description.
		"""
		return f"{self._repository}:{self._reference} - {self._commit._hash} - {self._commit._oneline}"


@export
class Project(SelfDescriptive):
	"""This data structure class describes a project."""

	_name:     str                #: Name of the project.
	_variant:  str                #: Variant of the project.
	_version:  SemanticVersion    #: Version of the project.

	_PUBLIC: ClassVar[tuple[str, ...]] = ("name", "variant", "version")  #: Names of the public properties.

	def __init__(
		self,
		name: str,
		version: Union[str, SemanticVersion, None] = None,
		variant: Nullable[str] = None
	) -> None:
		"""
		Initializes a project information.

		The version string is converted to a :class:`~pyTooling.Versioning.SemanticVersion`.

		:param name:    Name of the project.
		:param version: Optional, version of the project. Default: ``v0.0.0``.
		:param variant: Optional, variant of the project. Default: empty string.
		"""

		self._name    = name    if name    is not None else ""
		self._variant = variant if variant is not None else ""

		if isinstance(version, SemanticVersion):
			self._version = version
		elif isinstance(version, str):
			self._version = SemanticVersion.Parse(version)
		elif version is None:
			self._version = SemanticVersion.Parse("v0.0.0")

	@readonly
	def name(self) -> str:
		"""
		Read-only property to access the name of the project (:attr:`_name`).

		:returns: The project's name as string.
		"""
		return self._name

	@readonly
	def variant(self) -> str:
		"""
		Read-only property to access the variant name of the project (:attr:`_variant`).

		:returns: The project's variant as string.
		"""
		return self._variant

	@readonly
	def version(self) -> SemanticVersion:
		"""
		Read-only property to access the version of the project (:attr:`_version`).

		:returns: The project's version.
		"""
		return self._version

	def __str__(self) -> str:
		"""
		Return a string representation of a project.

		:returns: The project name, project variant and project version.
		"""
		return f"{self._name} - {self._variant} {self._version}"


@export
class Compiler(SelfDescriptive):
	_name:          str              #: Name of the compiler.
	_version:       SemanticVersion  #: Version of the compiler.
	_configuration: str              #: Compiler configuration.
	_options:       str              #: Compiler options (compiler flags).

	_PUBLIC: ClassVar[tuple[str, ...]] = ("name", "version", "configuration", "options")  #: Names of the public properties.

	def __init__(
		self,
		name: str,
		version: Union[str, SemanticVersion, None] = None,
		configuration: str = "",
		options: str = ""
	) -> None:
		"""
		Initializes a compiler information.

		The version string is converted to a :class:`~pyTooling.Versioning.SemanticVersion`.

		:param name:          Name of the compiler.
		:param version:       Optional, version of the compiler. Default: ``v0.0.0``.
		:param configuration: Optional, compiler configuration. Default: empty string.
		:param options:       Optional, compiler options (compiler flags). Default: empty string.
		"""

		self._name          = name          if name          is not None else ""
		self._configuration = configuration if configuration is not None else ""
		self._options       = options       if options       is not None else ""

		if isinstance(version, SemanticVersion):
			self._version = version
		elif isinstance(version, str):
			self._version = SemanticVersion.Parse(version)
		elif version is None:
			self._version = SemanticVersion.Parse("v0.0.0")

	@readonly
	def name(self) -> str:
		"""
		Read-only property to access the name of the compiler (:attr:`_name`).

		:returns: The compiler's name as string.
		"""
		return self._name

	@readonly
	def version(self) -> SemanticVersion:
		"""
		Read-only property to access the version of the compiler (:attr:`_version`).

		:returns: The compiler's version.
		"""
		return self._version

	@readonly
	def configuration(self) -> str:
		"""
		Read-only property to access the configuration of the compiler (:attr:`_configuration`).

		:returns: The compiler's configuration.
		"""
		return self._configuration

	@readonly
	def options(self) -> str:
		"""
		Read-only property to access the options of the compiler (:attr:`_options`).

		:returns: The compiler's options.
		"""
		return self._options

	def __str__(self) -> str:
		"""
		Return a string representation of a compiler.

		:returns: The compiler name and compiler version.
		"""
		return f"{self._name} - {self._version}"


@export
class Build(SelfDescriptive):
	_date:     date      #: Build date.
	_time:     time      #: Build time.
	_compiler: Compiler  #: Use compiler (and options) for the build.

	_PUBLIC: ClassVar[tuple[str, ...]] = ("date", "time", "compiler")  #: Names of the public properties.

	def __init__(self, date: date, time: time, compiler: Compiler) -> None:
		self._date = date
		self._time = time
		self._compiler = compiler

	@readonly
	def date(self) -> date:
		"""
		Read-only property to access the date of the build (:attr:`_date`).

		:returns: Date of the build as :class:`date`.
		"""
		return self._date

	@readonly
	def time(self) -> time:
		"""
		Read-only property to access the time of the build (:attr:`_time`).

		:returns: Time of the build as :class:`date`.
		"""
		return self._time

	@readonly
	def compiler(self) -> Compiler:
		"""
		Read-only property to access the compiler used for the build (:attr:`_compiler`).

		:returns: Compiler information.
		"""
		return self._compiler


@export
class Platforms(Enum):
	"""An enumeration of platforms supported by pyTooling."""
	Workstation = auto()    #: A local work station, server, PC or laptop.
	AppVeyor =    auto()    #: A CI service operated by `AppVeyor <https://www.appveyor.com/>`__.
	GitHub =      auto()    #: A CI service offered by `GitHub <https://github.com/>`__ called GitHub Actions.
	GitLab =      auto()    #: A CI service offered by `GitLab <https://about.gitlab.com/>`__.
	Travis =      auto()    #: A CI service operated by `Travis <https://www.travis-ci.com/>`__.


@export
class Platform(SelfDescriptive):
	""".. todo:: Platform needs documentation"""

	_ciService: str                                         #: Name of the CI service.
	_PUBLIC:  ClassVar[tuple[str, ...]] = ('ci_service', )  #: Names of the public properties.

	def __init__(self, ciService: str) -> None:
		self._ciService = ciService

	@readonly
	def ci_service(self) -> str:
		"""
		Read-only property to access the name of the CI service (:attr:`_ciService`).

		:returns: Name of the CI service.
		"""
		return self._ciService


@export
class BaseService(metaclass=ExtendedType):
	"""
	Base-class to collect platform and environment information.

	The information is read e.g. from environment variables.
	"""

	# @abstractmethod
	def GetPlatform(self) -> Platform:  # type: ignore[empty-body]
		"""
		.. todo::
		   getPlatform needs documentation
		"""


@export
class GitShowCommand(Enum):
	CommitDateTime =       auto()
	CommitAuthorName =     auto()
	CommitAuthorEmail =    auto()
	CommitCommitterName =  auto()
	CommitCommitterEmail = auto()
	CommitHash =           auto()
	CommitComment =        auto()


@export
class GitHelperMixin(metaclass=ExtendedType, mixin=True):
	__GIT_SHOW_COMMAND_TO_FORMAT_LOOKUP = {
		GitShowCommand.CommitHash:           "%H",
		GitShowCommand.CommitDateTime:       "%ct",
		GitShowCommand.CommitAuthorName:     "%an",
		GitShowCommand.CommitAuthorEmail:    "%ae",
		GitShowCommand.CommitCommitterName:  "%cn",
		GitShowCommand.CommitCommitterEmail: "%ce",
		GitShowCommand.CommitComment:        "%B",
	}

	def ExecuteGitShow(self, cmd: GitShowCommand, ref: str = "HEAD") -> str:
		format = f"--format='{self.__GIT_SHOW_COMMAND_TO_FORMAT_LOOKUP[cmd]}'"

		command = "git"
		arguments = ("show", "-s", format, ref)
		try:
			completed = subprocess_run((command, *arguments), stdout=PIPE, stderr=PIPE)
		except CalledProcessError as ex:
			raise ToolError(f"{command} {' '.join(arguments)}", str(ex))

		if completed.returncode == 0:
			comment = completed.stdout.decode("utf-8")
			return comment[1:-2]
		else:
			message = completed.stderr.decode("utf-8")
			raise ToolError(f"{command} {' '.join(arguments)}", message)


@export
class Versioning(ILineTerminal, GitHelperMixin):
	_variables: dict[str, Any]                     #: Collected variables by name.
	_platform:  Platforms = Platforms.Workstation  #: Detected platform.
	_service:   BaseService                        #: CI service or local workstation, the information is collected from.

	def __init__(self, terminal: ILineTerminal) -> None:
		super().__init__(terminal)

		self._variables = {
			"tool": Tool("pyVersioning", SemanticVersion.Parse(f"v{__version__}"))
		}

		if "APPVEYOR" in environ:
			self._platform = Platforms.AppVeyor
		elif "GITHUB_ACTIONS" in environ:
			self._platform = Platforms.GitHub
		elif "GITLAB_CI" in environ:
			self._platform = Platforms.GitLab
		elif "TRAVIS" in environ:
			self._platform = Platforms.Travis
		else:
			self._platform = Platforms.Workstation

		self.WriteDebug(f"Detected platform: {self._platform.name}")

	@readonly
	def Variables(self) -> dict[str, Any]:
		"""
		Read-only property to access the collected variables (:attr:`_variables`).

		:returns: Variable names and their values, e.g. ``tool``, ``git`` or ``project``.
		"""
		return self._variables

	@readonly
	def Platform(self) -> Platforms:
		"""
		Read-only property to access the detected platform (:attr:`_platform`).

		:returns: Local workstation or CI service, the program runs on.
		"""
		return self._platform

	def LoadDataFromConfiguration(self, config: Configuration) -> None:
		"""
		Preload versioning information from a configuration file.

		:param config: Configuration read from the configuration file.
		"""

		self._variables["version"] = self.GetVersion(config.project)
		self._variables["project"] = self.GetProject(config.project)
		self._variables["build"]   = self.GetBuild(config.build)

	def CollectData(self) -> None:
		"""Collect versioning information from environment including CI services (if available)."""

		from pyVersioning.AppVeyor      import AppVeyor
		from pyVersioning.CIService     import WorkStation
		from pyVersioning.GitLab        import GitLab
		from pyVersioning.GitHub        import GitHub
		from pyVersioning.Travis        import Travis

		if self._platform is Platforms.AppVeyor:
			self._service                = AppVeyor()
			self._variables["appveyor"]  = self._service.GetEnvironment()
		elif self._platform is Platforms.GitHub:
			self._service                = GitHub()
			self._variables["github"]    = self._service.GetEnvironment()
		elif self._platform is Platforms.GitLab:
			self._service                = GitLab()
			self._variables["gitlab"]    = self._service.GetEnvironment()
		elif self._platform is Platforms.Travis:
			self._service                = Travis()
			self._variables["travis"]    = self._service.GetEnvironment()
		else:
			self._service                = WorkStation()

		self._variables["git"]      = self.GetGitInformation()
		self._variables["platform"] = self._service.GetPlatform()
		self._variables["env"]      = self.GetEnvironment()

		self.CalculateData()

	def CalculateData(self) -> None:
		if self._variables["git"].tag != "":
			pass

	def GetVersion(self, config: Project) -> SemanticVersion:
		if config.version is not None:
			return config.version
		else:
			return SemanticVersion.Parse("0.0.0")

	def GetGitInformation(self) -> Git:
		return Git(
			commit=self.GetLastCommit(),
			tag=self.GetGitTag(),
			branch=self.GetGitLocalBranch(),
			repository=self.GetGitRemoteURL()
		)

	def GetLastCommit(self) -> Commit:
		dt = self.GetCommitDate()

		return Commit(
			hash=self.GetGitHash(),
			date=dt.date(),
			time=dt.time(),
			author=self.GetCommitAuthor(),
			committer=self.GetCommitCommitter(),
			comment=self.GetCommitComment()
		)

	def GetGitHash(self) -> str:
		if self._platform is not Platforms.Workstation:
			return self._service.GetGitHash()

		return self.ExecuteGitShow(GitShowCommand.CommitHash)

	def GetCommitDate(self) -> datetime:
		if self._platform is not Platforms.Workstation:
			return self._service.GetCommitDate()

		datetimeString = self.ExecuteGitShow(GitShowCommand.CommitDateTime)
		return datetime.fromtimestamp(int(datetimeString))

	def GetCommitAuthor(self) -> Person:
		return Person(
			name=self.GetCommitAuthorName(),
			email=self.GetCommitAuthorEmail()
		)

	def GetCommitAuthorName(self) -> str:
		return self.ExecuteGitShow(GitShowCommand.CommitAuthorName)

	def GetCommitAuthorEmail(self) -> str:
		return self.ExecuteGitShow(GitShowCommand.CommitAuthorEmail)

	def GetCommitCommitter(self) -> Person:
		return Person(
			name=self.GetCommitCommitterName(),
			email=self.GetCommitCommitterEmail()
		)

	def GetCommitCommitterName(self) -> str:
		return self.ExecuteGitShow(GitShowCommand.CommitCommitterName)

	def GetCommitCommitterEmail(self) -> str:
		return self.ExecuteGitShow(GitShowCommand.CommitCommitterEmail)

	def GetCommitComment(self) -> str:
		return self.ExecuteGitShow(GitShowCommand.CommitComment)

	def GetGitLocalBranch(self) -> str:
		if self._platform is not Platforms.Workstation:
			return self._service.GetGitBranch()

		command = "git"
		arguments = ("branch", "--show-current")
		try:
			completed = subprocess_run((command, *arguments), stdout=PIPE, stderr=PIPE)
		except CalledProcessError:
			return ""

		if completed.returncode == 0:
			return completed.stdout.decode("utf-8").split("\n")[0]
		else:
			message = completed.stderr.decode("utf-8")
			self.WriteFatal(f"Message from '{command} {' '.join(arguments)}': {message}")

	def GetGitRemoteBranch(self, localBranch: Nullable[str] = None) -> str:
		if self._platform is not Platforms.Workstation:
			return self._service.GetGitBranch()

		if localBranch is None:
			localBranch = self.GetGitLocalBranch()

		command = "git"
		arguments = ("config", f"branch.{localBranch}.merge")
		try:
			completed = subprocess_run((command, *arguments), stdout=PIPE, stderr=PIPE)
		except CalledProcessError:
			raise Exception()  # XXX: needs error message

		if completed.returncode == 0:
			return completed.stdout.decode("utf-8").split("\n")[0]
		else:
			message = completed.stderr.decode("utf-8")
			self.WriteFatal(f"Message from '{command} {' '.join(arguments)}': {message}")
			raise Exception()  # XXX: needs error message

	def GetGitRemote(self, localBranch: Nullable[str] = None) -> str:
		if localBranch is None:
			localBranch = self.GetGitLocalBranch()

		command = "git"
		arguments = ("config", f"branch.{localBranch}.remote")
		try:
			completed = subprocess_run((command, *arguments), stdout=PIPE, stderr=PIPE)
		except CalledProcessError:
			raise Exception()  # XXX: needs error message

		if completed.returncode == 0:
			return completed.stdout.decode("utf-8").split("\n")[0]
		elif completed.returncode == 1:
			self.WriteWarning(f"Branch '{localBranch}' is not pushed to a remote.")
			return f"(local) {localBranch}"
		else:
			message = completed.stderr.decode("utf-8")
			self.WriteFatal(f"Message from '{command} {' '.join(arguments)}': {message}")
			raise Exception()  # XXX: needs error message

	def GetGitTag(self) -> str:
		if self._platform is not Platforms.Workstation:
			return self._service.GetGitTag()

		command = "git"
		arguments = ("tag", "--points-at", "HEAD")
		try:
			completed = subprocess_run((command, *arguments), stdout=PIPE, stderr=PIPE)
		except CalledProcessError:
			raise Exception()  # XXX: needs error message

		if completed.returncode == 0:
			return completed.stdout.decode("utf-8").split("\n")[0]
		else:
			message = completed.stderr.decode("utf-8")
			self.WriteFatal(f"Message from '{command} {' '.join(arguments)}': {message}")
			raise Exception()  # XXX: needs error message

	def GetGitRemoteURL(self, remote: Nullable[str] = None) -> str:
		if self._platform is not Platforms.Workstation:
			return self._service.GetGitRepository()

		if remote is None:
			remote = self.GetGitRemote()

		command = "git"
		arguments = ("config", f"remote.{remote}.url")
		try:
			completed = subprocess_run((command, *arguments), stdout=PIPE, stderr=PIPE)
		except CalledProcessError:
			raise Exception()  # XXX: needs error message

		if completed.returncode == 0:
			return completed.stdout.decode("utf-8").split("\n")[0]
		else:
			message = completed.stderr.decode("utf-8")
			self.WriteFatal(f"Message from '{command} {' '.join(arguments)}': {message}")
			raise Exception()  # XXX: needs error message

	# 		self.WriteFatal(f"Message from '{command}': {message}")

	def GetProject(self, config: Project) -> Project:
		return Project(
			name=config.name,
			version=config.version,
			variant=config.variant
		)

	def GetBuild(self, config: Build) -> Build:
		dt = datetime.now()
		return Build(
			date=dt.date(),
			time=dt.time(),
			compiler=self.GetCompiler(config.compiler)
		)

	def GetCompiler(self, config: Compiler) -> Compiler:
		return Compiler(
			name=config.name,
			version=SemanticVersion.Parse(config.version),
			configuration=config.configuration,
			options=config.options
		)

	def GetEnvironment(self) -> Any:
		env = {}
		for key, value in environ.items():
			if not key.isidentifier():
				self.WriteWarning(f"Skipping environment variable '{key}', because it's not a valid Python identifier.")
				continue
			key = key.replace("(", "_")
			key = key.replace(")", "_")
			key = key.replace(" ", "_")
			env[key] = value

		def func(s) -> Generator[tuple[str, Any], None, None]:
			for e in env.keys():
				yield e, s.__getattribute__(e)

		Environment = make_dataclass(
			"Environment",
			[(name, str) for name in env.keys()],
			# bases=(SelfDescriptive,),
			namespace={
				"as_dict":       lambda self: env,
				"Keys":          lambda self: env.keys(),
				"KeyValuePairs": lambda self: func(self)
			},
			# slots=True,
			repr=True
		)

		return Environment(**env)

	def FillOutTemplate(self, template: str, **kwargs) -> str:
		# apply variables
		try:
			return template.format(**self._variables, **kwargs)
		except AttributeError as ex:
			self.WriteFatal(f"Syntax error in template. Accessing field '{ex.name}' of '{getTypeName(ex.obj)}'.")
