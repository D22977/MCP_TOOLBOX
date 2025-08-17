// bmad-project/bmad.config.js
module.exports = {
  // This is a basic configuration structure.
  // You would need to adjust this based on actual BMAD requirements.
  agents: [
    {
      name: 'BMAD_PM',
      role: 'product_manager',
      entrypoint: '.bmad-core/agents/pm_agent.js'
    },
    {
      name: 'BMAD_BA',
      role: 'business_analyst',
      entrypoint: '.bmad-core/agents/ba_agent.js'
    }
  ],
  // Add other configuration options as needed
};