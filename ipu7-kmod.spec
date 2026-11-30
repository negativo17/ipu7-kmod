%global commit be28ac0f2c2e7885858b48d24867acdd01f6219a
%global shortcommit %{sub %{commit} 1 7}
%global date 20261123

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

# The Intel CVS (intel_cvs) sensing controller, which hands the sensor over to
# the IPU7, is in the kernel since 7.2 and is no longer built out of tree.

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
* Mon Nov 30 2026 Simone Caronni <negativo17@gmail.com> - 0^20261123gitbe28ac0-1
- Update to latest snapshot.

* Fri Oct 30 2026 Simone Caronni <negativo17@gmail.com> - 0^20261021git484d713-1
- Update to latest snapshot.

* Wed Sep 16 2026 Simone Caronni <negativo17@gmail.com> - 0^20260812git495acc9-2
- Drop the akmod-vision dependency, intel_cvs is in the kernel since 7.2.

* Wed Aug 12 2026 Simone Caronni <negativo17@gmail.com> - 0^20260812git495acc9-1
- Update to latest snapshot.

* Wed Jul 08 2026 Simone Caronni <negativo17@gmail.com> - 0^20260630gitba5db74-3
- Require akmod-vision specifically, so the akmod flavour is not satisfied by
  the DKMS vision variant.

* Wed Jul 08 2026 Simone Caronni <negativo17@gmail.com> - 0^20260630gitba5db74-2
- Require the vision-kmod (Intel CVS) kernel module.

* Wed Jul 08 2026 Simone Caronni <negativo17@gmail.com> - 0^20260630gitba5db74-1
- First build.
