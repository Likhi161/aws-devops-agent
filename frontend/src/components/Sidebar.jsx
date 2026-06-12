import React from 'react';

const Sidebar = () => {
  return (
    <div className="w-64 bg-[#1b232e] border-r border-[#2c3643] flex flex-col h-full">
      <div className="p-4 border-b border-[#2c3643]">
        <h1 className="text-xl font-bold text-aws-orange">AWS Copilot</h1>
        <p className="text-xs text-gray-400 mt-1">DevOps Agent</p>
      </div>
      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        <div className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-2">Services</div>
        <div className="p-2 hover:bg-[#232f3e] rounded cursor-pointer text-sm">EC2 Instances</div>
        <div className="p-2 hover:bg-[#232f3e] rounded cursor-pointer text-sm">S3 Buckets</div>
        <div className="p-2 hover:bg-[#232f3e] rounded cursor-pointer text-sm">RDS Databases</div>
        <div className="p-2 hover:bg-[#232f3e] rounded cursor-pointer text-sm">CloudWatch</div>
        <div className="p-2 hover:bg-[#232f3e] rounded cursor-pointer text-sm">Cost Explorer</div>
      </div>
    </div>
  );
};

export default Sidebar;
