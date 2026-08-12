%global commit 495acc90feb09d8008c0a6228fb8bb4c6415ca62
%global shortcommit %{sub %{commit} 1 7}
%global date 20260812

# Build only the akmod package and no kernel module packages:
%define buildforkernels akmod

%global debug_package %{nil}

Name:       ipu7-kmod
Version:    0^%{date}git%{shortcommit}
Release:    1%{?dist}
Summary:    Kernel drivers for the IPU7 and sensors
License:    GPL-2.0-only
URL:        https://github.com/intel/ipu7-drivers

Source0:    %{url}/archive/%{commit}.tar.gz#/ipu7-drivers-%{shortcommit}.tar.gz

# The IPU7 modules need the Intel CVS (vision) kernel module; match the akmod
# flavour so it does not get satisfied by the DKMS variant:
%global AkmodsBuildRequires akmod-vision

# Get the needed BuildRequires (in parts depending on what we build for):
BuildRequires:  kmodtool

# kmodtool does its magic here:
%{expand:%(kmodtool --target %{_target_cpu} --repo negativo17.org --kmodname %{name} %{?buildforkernels:--%{buildforkernels}} %{?kernels:--for-kernels "%{?kernels}"} 2>/dev/null) }

%description
Kernel drivers for the IPU7 and sensors. It supports MIPI cameras through the
IPU7 on Intel Lunar Lake and Panther Lake platforms.

On kernels that already ship the intel-ipu7 and intel-ipu7-isys modules, only
the out-of-tree intel-ipu7-psys module is built.

%prep
# Error out if there was something wrong with kmodtool:
%{?kmodtool_check}
# Print kmodtool output for debugging purposes:
kmodtool  --target %{_target_cpu}  --repo negativo17.org --kmodname %{name} %{?buildforkernels:--%{buildforkernels}} %{?kernels:--for-kernels "%{?kernels}"} 2>/dev/null

%autosetup -p1 -n ipu7-drivers-%{commit}
rm -fr dkms.conf .github patch

for kernel_version in %{?kernel_versions}; do
    mkdir _kmod_build_${kernel_version%%___*}
    cp -fr drivers include Makefile _kmod_build_${kernel_version%%___*}
done

%build
for kernel_version in %{?kernel_versions}; do
    pushd _kmod_build_${kernel_version%%___*}/
        %make_build -C "${kernel_version##*___}" M=$(pwd) modules
    popd
done

%install
for kernel_version in %{?kernel_versions}; do
    # Print out modules that are getting built:
    find _kmod_build_${kernel_version%%___*} -name "*.ko"
    mkdir -p %{buildroot}/%{kmodinstdir_prefix}/${kernel_version%%___*}/%{kmodinstdir_postfix}/
    install -p -m 0755 \
        _kmod_build_${kernel_version%%___*}/drivers/media/pci/intel/ipu7/psys/*.ko \
        %{buildroot}/%{kmodinstdir_prefix}/${kernel_version%%___*}/%{kmodinstdir_postfix}/
done
%{?akmod_install}

%changelog
* Wed Aug 12 2026 Simone Caronni <negativo17@gmail.com> - 0^20260812git495acc9-1
- Update to latest snapshot.

* Wed Jul 08 2026 Simone Caronni <negativo17@gmail.com> - 0^20260630gitba5db74-3
- Require akmod-vision specifically, so the akmod flavour is not satisfied by
  the DKMS vision variant.

* Wed Jul 08 2026 Simone Caronni <negativo17@gmail.com> - 0^20260630gitba5db74-2
- Require the vision-kmod (Intel CVS) kernel module.

* Wed Jul 08 2026 Simone Caronni <negativo17@gmail.com> - 0^20260630gitba5db74-1
- First build.
