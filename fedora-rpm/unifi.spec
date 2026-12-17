# Prebuilt vendor binaries: no debuginfo, no stripping, leave the jars untouched
%global debug_package %{nil}
%global __strip /bin/true
%global __jar_repack %{nil}
%global __brp_add_determinism /bin/true
%global _build_id_links none

# Bundled private libraries must not show up as system-wide provides
%global __provides_exclude_from ^%{_prefix}/lib/unifi/.*$

# Upstream hardcodes /usr/lib/unifi, also on 64 bit
%global unifidir %{_prefix}/lib/unifi

Name:           unifi
Version:        11.1.61
Release:        1%{?dist}
Summary:        Ubiquiti UniFi Network server

License:        LicenseRef-Ubiquiti-Proprietary
URL:            https://ui.com
# Downloaded and renamed by getsources4RPM.sh
Source0:        https://dl.ui.com/unifi/%{version}/UniFi.unix.zip#/UniFi-%{version}.unix.zip
# Not part of the zip file, taken from the Debian packaging
Source1:        unifi.service
Source2:        unifi-network-service-helper
Source3:        unifi-network-service-common
Source4:        unifi.logrotate
Source5:        unifi.sysusers

# Only these two have native libraries in the zip file
ExclusiveArch:  x86_64 aarch64

BuildRequires:  unzip
BuildRequires:  systemd-rpm-macros

Requires:       java-25-headless
Requires:       (mongodb-org-server >= 3.6.0 with mongodb-org-server < 8.1.0)
Requires:       logrotate
Requires:       procps-ng
Requires:       util-linux
%{?systemd_requires}

Provides:       unifi-controller = %{version}-%{release}

%description
Ubiquiti UniFi server is a centralized management system for UniFi suite of
devices. After the UniFi server is installed, the UniFi Network application
can be accessed on any web browser. The UniFi Network application allows the
operator to instantly provision thousands of UniFi devices, map out network
topology, quickly manage system traffic, and further provision individual
UniFi devices.

%prep
%autosetup -n UniFi

# Keep only the native libraries of the target architecture
find lib/native/Linux -mindepth 1 -maxdepth 1 ! -name %{_target_cpu} -exec rm -r {} +

%build
# Nothing to build, upstream ships binaries only

%install
install -d %{buildroot}%{unifidir}/bin
cp -a dl lib webapps %{buildroot}%{unifidir}/
ln -s %{_bindir}/mongod %{buildroot}%{unifidir}/bin/mongod

# The service helper compares these link targets literally, keep /var/run
ln -s %{_sharedstatedir}/unifi %{buildroot}%{unifidir}/data
ln -s %{_localstatedir}/log/unifi %{buildroot}%{unifidir}/logs
ln -s %{_localstatedir}/run/unifi %{buildroot}%{unifidir}/run

install -d -m 0750 %{buildroot}%{_sharedstatedir}/unifi
install -d -m 0750 %{buildroot}%{_localstatedir}/log/unifi

install -D -p -m 0644 %{SOURCE1} %{buildroot}%{_unitdir}/unifi.service
install -D -p -m 0755 %{SOURCE2} %{buildroot}/usr/sbin/unifi-network-service-helper
install -D -p -m 0755 %{SOURCE3} %{buildroot}/usr/sbin/unifi-network-service-common
install -D -p -m 0644 %{SOURCE4} %{buildroot}%{_sysconfdir}/logrotate.d/unifi
install -D -p -m 0644 %{SOURCE5} %{buildroot}%{_sysusersdir}/unifi.conf

%post
%systemd_post unifi.service

%preun
%systemd_preun unifi.service

%postun
%systemd_postun_with_restart unifi.service

%files
%doc readme.txt
%{unifidir}
%{_unitdir}/unifi.service
%{_sysusersdir}/unifi.conf
/usr/sbin/unifi-network-service-helper
/usr/sbin/unifi-network-service-common
%config(noreplace) %{_sysconfdir}/logrotate.d/unifi
%attr(0750,unifi,unifi) %dir %{_sharedstatedir}/unifi
%attr(0750,unifi,unifi) %dir %{_localstatedir}/log/unifi

%changelog
* Thu Dec 17 2026 Udo Seidel <udoseidel@gmx.de> - 11.1.61-1
- Upgrade

* Thu Dec 17 2026 Udo Seidel <udoseidel@gmx.de> - 10.6.109-1
- Initial package
