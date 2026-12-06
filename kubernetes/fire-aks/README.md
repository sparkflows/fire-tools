# Run Sparkflows on Minikube

## Install Minikube on MacOS

To install Minikube on macOS, follow these steps:

### Step 1: Install Homebrew (if not already installed)
Homebrew is a popular package manager for macOS and is the easiest way to install Minikube. To check if you have Homebrew installed, open a terminal and run:

```bash
brew --version
```

If Homebrew is not installed, you can install it by running:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
Follow the instructions on the terminal to complete the installation.

### Step 2: Install Minikube using Homebrew
Once Homebrew is installed, you can easily install Minikube with the following command:

```bash
brew install minikube
```
This will download and install Minikube along with any required dependencies.

### Step 3: Install a Virtualization Driver
Minikube requires a hypervisor to run the virtual machine. You can use either VirtualBox, Docker, or macOS’s native HyperKit driver.

#### Option 1: Install VirtualBox (if you prefer using VirtualBox)
To install VirtualBox, run:

```bash
brew install --cask virtualbox
```
After installation, you can run VirtualBox from your Applications folder.

#### Option 2: Use Docker Desktop (if Docker is installed)
If you already have Docker Desktop installed, you can use it as the driver for Minikube. To install Docker Desktop:

Download Docker Desktop for macOS from here.
Open the .dmg file and follow the installation instructions.
Launch Docker Desktop and make sure it's running before starting Minikube.
### Step 4: Start Minikube
Now that Minikube and a hypervisor are installed, you can start a Kubernetes cluster with Minikube. Use the following command:

```bash
minikube start
```
By default, Minikube will use Docker as the driver if it detects Docker Desktop is running. If you want to specify a different driver (e.g., VirtualBox), you can use the --driver flag:

```bash
minikube start --driver=virtualbox
```
Minikube will download the required Kubernetes images and set up the cluster. This might take some time, depending on your internet connection and system performance.

### Step 5: Verify Installation
Once the cluster is up and running, verify the status of your Minikube cluster with:

```bash
minikube status
```
To interact with your Kubernetes cluster, you can use the kubectl command-line tool, which should have been installed automatically with Minikube. Check if kubectl is working:

```bash
kubectl version
```
You should see the version of your Kubernetes client and server.

### Step 6: Access Kubernetes Dashboard (Optional)
Minikube includes a simple web-based Kubernetes dashboard that you can access:

```bash
minikube dashboard
```
This will open the dashboard in your default web browser, allowing you to manage your Kubernetes resources visually.

### Step 7: Stop Minikube (when you're done)
To stop your Minikube cluster, use:

```bash
minikube stop
```
This will stop the virtual machine running the Kubernetes cluster.

## Install Minikube on Windows

### Step 1: Install Chocolatey (if not already installed)
Chocolatey is a popular package manager for Windows, and it's an easy way to install Minikube. To check if Chocolatey is installed, open PowerShell as Administrator and run:

```powershell
choco --version
```
If Chocolatey is not installed, you can install it by running this command in PowerShell as Administrator:

```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
```
Once the installation is complete, you may need to restart your PowerShell or Command Prompt for the changes to take effect.

### Step 2: Install Minikube using Chocolatey
Now that you have Chocolatey installed, you can install Minikube by running the following command in PowerShell or Command Prompt (as Administrator):

```powershell
choco install minikube
```
This will download and install Minikube and any required dependencies. After the installation, you can check that Minikube is correctly installed by running:

```powershell
minikube version
```
### Step 3: Install a Virtualization Driver
Minikube needs a hypervisor to run the Kubernetes cluster on your machine. You can use Hyper-V, VirtualBox, or Docker as the virtualization driver.

#### Option 1: Install Hyper-V (Windows Pro or Enterprise)
If you are using Windows Pro or Enterprise, you can use Hyper-V as the driver. To enable Hyper-V:

Open PowerShell as Administrator and run the following command to enable Hyper-V:

```powershell
dism.exe /Online /Enable-Feature:Microsoft-Hyper-V-All /All /LimitAccess /Restart
```
After your computer restarts, Hyper-V will be enabled. You can confirm by running:

```powershell
Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V-All
```

#### Option 2: Install VirtualBox (if Hyper-V is not available)
If you're using Windows Home or prefer to use VirtualBox, follow these steps:

Download and install VirtualBox from here.
Follow the installation instructions and then restart your computer if necessary.
#### Option 3: Install Docker Desktop (Windows 10/11)
If you prefer to use Docker as the driver, you can install Docker Desktop:

Download Docker Desktop from Docker’s website.
Install it and follow the setup instructions.
After installation, open Docker Desktop and ensure it is running before starting Minikube.

### Step 4: Start Minikube
Once Minikube and the virtualization driver are installed, you can start the Kubernetes cluster.

Open PowerShell or Command Prompt and run:

```powershell
minikube start
```
By default, Minikube will try to use Hyper-V if enabled or Docker if running. If you need to specify a driver (e.g., VirtualBox), use:

```powershell
minikube start --driver=virtualbox
```
Minikube will download the required Kubernetes images and set up the virtual machine. This may take some time depending on your system and internet speed.

### Step 5: Verify Installation
To ensure that Minikube is running correctly, run the following command:

```powershell
minikube status
```
This will show the status of your Minikube VM and the Kubernetes cluster.

You can also verify that kubectl (Kubernetes CLI) is working by running:

```powershell
kubectl version
```
This will return both the client and server version of Kubernetes.

### Step 6: Access Kubernetes Dashboard (Optional)
Minikube comes with a simple web-based Kubernetes dashboard. To open it, run:

```powershell
minikube dashboard
```
This will open the Kubernetes Dashboard in your default web browser.

### Step 7: Stop Minikube (when you're done)
When you're finished, you can stop the Minikube cluster by running:

```powershell
minikube stop
```
This will stop the virtual machine running the Kubernetes cluster.

## Install kubectl and Helm on Mac

### a. You can install kubectl using Homebrew (recommended) or manually.

#### Using Homebrew (most common method):
Install Homebrew if it's not already installed:
Open a terminal and run the following command:
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
Install kubectl:
Once Homebrew is installed, you can install kubectl by running:
```bash
brew install kubectl
```
Verify installation:
Check that kubectl is installed correctly by running:
```bash
kubectl version --client
```

### b. Install Helm
Helm is also typically installed using Homebrew or manually.

Using Homebrew (most common method):
Install Helm:
Run the following command to install Helm via Homebrew:
```bash
brew install helm
```
Verify installation:
Confirm the installation by running:

```bash
helm version
```
## Install kubectl and Helm on Windows

### a. Install kubectl
You can install kubectl on Windows using Chocolatey, Windows Subsystem for Linux (WSL), or manually.

Using Chocolatey (most common method):
Install Chocolatey (if not already installed):
Open PowerShell as Administrator and run the following command to install Chocolatey:
```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
```
#### Install kubectl using Chocolatey:
Run the following command:
```powershell
choco install kubernetes-cli
```
#### Verify installation:
After installation, verify that kubectl is installed by running:
```powershell
kubectl version --client
```

### b. Install Helm
You can install Helm on Windows using Chocolatey or manually.

#### Using Chocolatey (most common method):
Install Helm using Chocolatey:
Open PowerShell as Administrator and run the following command:

```powershell
choco install kubernetes-helm
```

#### Verify installation:
Once Helm is installed, verify by running:

```powershell
helm version
```

### Install Sparkflows on Minikube using helm chart
The helm chart is stored in the current directory. This installation will use H2 database.

Run the below command to install Sparkflows
```bash
helm install sparkflows fire-dev
```

Verify the installation using the kubectl command
```
kubectl get pods
```
