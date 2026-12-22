from conan import ConanFile
from conan.tools.cmake import CMake
from conan.tools.files import copy
import os

class SupercellWxConan(ConanFile):
    settings   = ("os", "compiler", "build_type", "arch")
    requires   = ("boost/1.93.0",
                  "cpr/1.15.1",
                  "fontconfig/2.17.1",
                  "geographiclib/2.6",
                  "geos/3.15.0",
                  "glm/1.0.3",
                  "gtest/1.18.0",
                  "libcurl/8.24.0",
                  "libjpeg/9f",
                  "libpng/1.6.59",
                  "libtiff/4.7.2",
                  "libxml2/2.15.4",
                  "libzip/1.12.1",
                  "openssl/3.6.5",
                  "range-v3/cci.20240905",
                  "re2/20251105",
                  "spdlog/1.17.0",
                  "sqlite3/3.55.0",
                  "vulkan-loader/1.4.357.0",
                  "zlib/1.4")
    generators = ("CMakeDeps")
    default_options = {"boost/*:without_cobalt" : True}

    def configure(self):
        if self.settings.os == "Windows":
            self.options["libcurl"].with_ssl = "schannel"
            # LGPL libraries must be built as shared if source (or intermediate
            # objects) is not provided. Source is provided, so we don't need to
            # build it as shared. This is preferred, as unsigned DLLs cause
            # issues on Windows.
            # self.options["geos"].shared     = True
            # self.options["libiconv"].shared = True
        elif self.settings.os == "Linux":
            self.options["geos"].shared       = True
            self.options["libiconv"].shared   = True
            self.options["openssl"].shared    = True
            self.options["libcurl"].ca_bundle = "none"
            self.options["libcurl"].ca_path   = "none"
            # onetbb requires option hwloc/*:shared=True
            self.options["hwloc"].shared      = True
        elif self.settings.os == "Macos":
            self.options["geos"].shared       = True
            self.options["libiconv"].shared   = True
            self.options["openssl"].shared    = True
            self.options["libcurl"].ca_bundle = "none"
            self.options["libcurl"].ca_path   = "none"

    def requirements(self):
        if self.settings.os == "Linux":
            self.requires("opengl/system")
            self.requires("glu/system")
            self.requires("onetbb/2023.1.0")

        # Force dependency graph (fontconfig) to use a newer version of freetype
        self.requires("freetype/2.15.0", force=True)

    def generate(self):
        build_folder = os.path.join(self.build_folder,
                                    "..",
                                    str(self.settings.build_type),
                                    self.cpp_info.bindirs[0])

        for dep in self.dependencies.values():
            if dep.cpp_info.bindirs:
                copy(self, "*.dll", dep.cpp_info.bindirs[0], build_folder)
            if dep.cpp_info.libdirs:
                copy(self, "*.dylib", dep.cpp_info.libdirs[0], build_folder)

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        cmake = CMake(self)
        cmake.install()
