%global	_disable_ld_no_undefined 0
# Needed because we mix different compilers (clang and gfortran)
%global	_disable_lto 1

%define	major	320
%define	hl_major	320
%define	forfan_major	320

%define	libname %mklibname hdf5
%define	libname_hl %mklibname hdf5_hl
%define	devname %mklibname %{name} -d

# Optionally run checks
%bcond_with check

Summary:	High-performance data management and storage suite
Name:		hdf5
Version:	2.3.1
Release:	1
# See included LICENSE
License:	distributable
Group:		System/Libraries
Url:		https://www.hdfgroup.org/solutions/hdf5/
Source0:	https://github.com/HDFGroup/hdf5/releases/download/hdf5_%{version}/hdf5-%{version}.tar.gz
Source100:	hdf5.rpmlintrc
# Installed h5fuse comes from this script. Subfiling is off, but the
# script is still installed.
Patch0:		hdf5-1-14.6-fix-shebang.patch
BuildRequires:	cmake
BuildRequires:	ninja
BuildRequires:	gcc-gfortran
BuildRequires:	jdk-current
%ifnarch %{armx} riscv64
BuildRequires:	atomic-devel
BuildRequires:	quadmath-devel
%endif
BuildRequires:	pkgconfig(zlib)

%description
HDF5 is a library and file format for storing scientific data.
2.3.1 is a security release. The default file format stays 1.8, and
the shared library SONAME is libhdf5.so.320.

%files
%doc LICENSE release_docs/HISTORY-2.X.md
%{_bindir}/h5*

#-----------------------------------------------------------------------------

%package -n %{libname}
Summary:	HDF5 libraries
Group:		System/Libraries

%description -n %{libname}
This package contains the libraries needed to run programs dynamically
linked with hdf5 libraries.

%files -n %{libname}
%{_libdir}/libhdf5.so.%{major}*
%{_libdir}/libhdf5_cpp.so.%{major}*
%{_libdir}/libhdf5_fortran.so.%{forfan_major}*
%{_libdir}/libhdf5_f90cstub.so.%{forfan_major}*
%{_libdir}/libhdf5_tools.so.%{major}*

#-----------------------------------------------------------------------------

%package -n %{libname_hl}
Summary:	HDF5 high level libraries
Group:		System/Libraries

%description -n %{libname_hl}
This package contains the high level libraries needed to run programs
dynamically linked with hdf5 libraries.

%files -n %{libname_hl}
%{_libdir}/libhdf5_hl.so.%{hl_major}*
%{_libdir}/libhdf5_hl_cpp.so.%{hl_major}*
%{_libdir}/libhdf5_hl_fortran.so.%{hl_major}*
%{_libdir}/libhdf5_hl_f90cstub.so.%{hl_major}*

#-----------------------------------------------------------------------------

%package -n %{devname}
Summary:	Devel libraries and header files for hdf5 development
Group:		Development/C
Provides:	%{name}-devel = %{EVRD}
Provides:	%{libname}-devel = %{EVRD}
Requires:	%{libname} = %{EVRD}
Requires:	%{libname_hl} = %{EVRD}
%rename		%{_lib}hdf5-static-devel

%description -n %{devname}
This package provides devel libraries and header files needed
for applications that use the hdf5 library.

%files -n %{devname}
%{_libdir}/*.so
%{_libdir}/libhdf5.settings
%{_libdir}/pkgconfig/hdf5*.pc
%{_libdir}/cmake/hdf5/
%{_includedir}/*.h
%{_includedir}/*.inc
%{_includedir}/*.mod
%dir %{_includedir}/mod
%{_includedir}/mod/

#-----------------------------------------------------------------------------

%package -n java-hdf5
Summary:	Java library for dealing with data in the HDF5 file format
Group:		Development/Java
Requires:	%{libname} = %{EVRD}

%description -n java-hdf5
Java library for dealing with data in the HDF5 file format.

%files -n java-hdf5
%{_libdir}/libhdf5_java.so.%{major}*
%{_datadir}/java/*.jar

#-----------------------------------------------------------------------------

%prep
%autosetup -p1 -n %{name}-%{version}

find . -name '*.[ch]' -o -name '*.f90' -exec chmod -x {} +

%build
. %{_sysconfdir}/profile.d/90java.sh

# 2.x is CMake only. Autotools were removed. ROS3 wants aws-c-s3,
# which is not packaged, so that VFD stays off. Szip stays off.
# Parallel stays off, matching the previous cooker build.
# %cmake does not pass a generator. The cooker build root has no make.
%cmake \
	-G Ninja \
	-DHDF5_BUILD_CPP_LIB=ON \
	-DHDF5_BUILD_FORTRAN=ON \
	-DHDF5_BUILD_HL_LIB=ON \
	-DHDF5_BUILD_JAVA=ON \
	-DHDF5_ENABLE_JNI=ON \
	-DHDF5_BUILD_TOOLS=ON \
	-DHDF5_BUILD_EXAMPLES=OFF \
	-DBUILD_TESTING=OFF \
	-DHDF5_ENABLE_PARALLEL=OFF \
	-DHDF5_ENABLE_ZLIB_SUPPORT=ON \
	-DZLIB_USE_EXTERNAL=OFF \
	-DHDF5_ENABLE_SZIP_SUPPORT=OFF \
	-DHDF5_ENABLE_ROS3_VFD=OFF \
	-DHDF5_ENABLE_PLUGIN_SUPPORT=OFF \
	-DHDF5_ALLOW_EXTERNAL_SUPPORT=NO \
	-DHDF5_ONLY_SHARED_LIBS=ON \
	-DHDF5_USE_GNU_DIRS=ON \
	-DHDF5_INSTALL_MOD_FORTRAN=SHARED
%ninja

%install
. %{_sysconfdir}/profile.d/90java.sh

%ninja_install -C build

mkdir -p %{buildroot}%{_datadir}/java
mv %{buildroot}%{_libdir}/*.jar %{buildroot}%{_datadir}/java/
cd %{buildroot}%{_datadir}/java
if [ ! -e jarhdf5.jar ]; then
	ln -s jarhdf5-*.jar jarhdf5.jar
fi

%if %{with check}
%check
%ninja -C build test || echo "hdf5 tests failed"
%endif
