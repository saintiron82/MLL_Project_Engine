from setuptools import setup, find_packages
from mll_project_engine.config import PACKAGE_NAME, PACKAGE_VERSION, PACKAGE_DESCRIPTION

setup(
    name=PACKAGE_NAME,
    version=PACKAGE_VERSION,
    description=PACKAGE_DESCRIPTION,
    author="SaintIron",
    packages=find_packages(),
    install_requires=[
        # 여기에 필요한 외부 패키지 명시 (예: 'numpy', 'pandas')
    ],
    python_requires='>=3.7',
    include_package_data=True,
    zip_safe=False,
)
